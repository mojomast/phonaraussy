from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .models import TalkBlock, VoiceBaseline, SymptomCheck


@dataclass
class LoadForecast:
    total_phonation_minutes: float
    projected_load_score: float
    recovery_gap_count: int
    high_risk_blocks: list[str]
    risk_band: str
    suggested_changes: list[str]
    safety_banner: str

    def as_dict(self) -> dict:
        return {
            "total_phonation_minutes": self.total_phonation_minutes,
            "projected_load_score": self.projected_load_score,
            "recovery_gap_count": self.recovery_gap_count,
            "high_risk_blocks": self.high_risk_blocks,
            "risk_band": self.risk_band,
            "suggested_changes": self.suggested_changes,
            "safety_banner": self.safety_banner,
        }


def risk_band(score: float, baseline: VoiceBaseline, symptoms: Iterable[SymptomCheck] = ()) -> str:
    symptom_load = sum(s.severity for s in symptoms)
    if baseline.red_flags or baseline.clinician_constraints:
        return "stop-and-escalate"
    if score >= 260 or symptom_load >= 14:
        return "redesign-day"
    if score >= 150 or symptom_load >= 7:
        return "high"
    if score >= 80:
        return "moderate"
    return "green"


def find_recovery_gaps(blocks: list[TalkBlock]) -> int:
    return sum(1 for b in blocks if b.phonation_minutes() >= 35 and b.recovery_after_minutes < 10)


def intervention_ladder(block: TalkBlock) -> list[str]:
    ideas: list[str] = []
    if not block.amplification and (block.loudness in {"raised", "projected", "shouting"} or block.audience_size >= 12):
        ideas.append("Use a microphone/amplifier before increasing loudness.")
    if block.background_noise in {"noisy", "very_noisy"}:
        ideas.append("Reduce competing noise: close doors/windows, move away from fans/traffic/music, or use chat/visual cues.")
    if block.talking_fraction > 0.65:
        ideas.append("Shift part of the block to written directions, participant read-aloud, turn-taking, or asynchronous notes.")
    if block.recovery_after_minutes < 10 and block.phonation_minutes() >= 30:
        ideas.append("Schedule a 10–15 minute vocal nap immediately afterward.")
    if block.outdoor_or_large_room:
        ideas.append("Move closer to listeners or change layout so projection is not the default.")
    return ideas or ["Keep the block as planned; maintain hydration access and avoid throat-clearing loops."]


def analyze_day(baseline: VoiceBaseline, blocks: list[TalkBlock], symptoms: list[SymptomCheck] | None = None) -> LoadForecast:
    symptoms = symptoms or []
    scores = [(b.title, b.load_score(baseline)) for b in blocks]
    total_phonation = round(sum(b.phonation_minutes() for b in blocks), 2)
    total_score = round(sum(s for _, s in scores), 2)
    high_blocks = [name for name, score in scores if score >= 60]
    gaps = find_recovery_gaps(blocks)
    suggestions: list[str] = []
    for block in blocks:
        if block.title in high_blocks or block.recovery_after_minutes < 10 or block.background_noise in {"noisy", "very_noisy"}:
            suggestions.extend(intervention_ladder(block))
    # preserve order, unique
    deduped = list(dict.fromkeys(suggestions))
    banner = escalation_note(baseline, symptoms)
    return LoadForecast(total_phonation, total_score, gaps, high_blocks, risk_band(total_score, baseline, symptoms), deduped[:8], banner)


def escalation_note(baseline: VoiceBaseline, symptoms: list[SymptomCheck]) -> str:
    if baseline.red_flags:
        return "STOP: concerning symptoms present (" + ", ".join(baseline.red_flags) + "). Seek urgent professional guidance; do not optimize around this."
    if baseline.clinician_constraints:
        return "Follow clinician restrictions first; use Phonara only for documentation and conservative pacing."
    if any(not s.recovered_by_morning for s in symptoms) or sum(s.hoarseness for s in symptoms) >= 6:
        return "Persistent or recurring hoarseness: reduce load and prepare notes for a doctor or speech-language professional."
    if sum(s.throat_clearing for s in symptoms) >= 6:
        return "Throat-clearing loop detected: reduce irritants and document recurrence; consider professional advice if it persists."
    return "No medical diagnosis made. Use this as conservative pacing guidance; seek care for persistent, severe, unexplained, or worrying voice changes."
