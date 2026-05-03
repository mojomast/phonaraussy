from __future__ import annotations

import json
from .engine import LoadForecast
from .models import TalkBlock, VoiceBaseline, SymptomCheck


def render_report(baseline: VoiceBaseline, blocks: list[TalkBlock], forecast: LoadForecast, symptoms: list[SymptomCheck] | None = None) -> str:
    symptoms = symptoms or []
    lines: list[str] = []
    lines.append("PHONARA VOICE-LOAD PACING BOARD")
    lines.append("=" * 39)
    lines.append(f"Baseline: {baseline.voice_state.value} | factor {baseline.risk_factor}")
    lines.append(f"Phonation minutes: {forecast.total_phonation_minutes:.1f}")
    lines.append(f"Projected load score: {forecast.projected_load_score:.1f} [{forecast.risk_band.upper()}]")
    lines.append(f"Recovery gaps: {forecast.recovery_gap_count}")
    lines.append("")
    lines.append("Timeline")
    for block in blocks:
        score = block.load_score(baseline)
        bar = "█" * max(1, min(30, int(score / 8)))
        lines.append(f"  {block.start}-{block.end} {block.title:<24} {block.phonation_minutes():>5.1f} min {score:>6.1f} {bar}")
    lines.append("")
    lines.append("High-demand blocks: " + (", ".join(forecast.high_risk_blocks) or "none"))
    lines.append("Recovery / reduction ladder")
    for idx, suggestion in enumerate(forecast.suggested_changes, 1):
        lines.append(f"  {idx}. {suggestion}")
    lines.append("")
    if symptoms:
        lines.append("Symptom notes")
        for s in symptoms:
            lines.append(f"  {s.time}: severity {s.severity} (effort {s.effort}, hoarseness {s.hoarseness}, clearing {s.throat_clearing})")
        lines.append("")
    lines.append("Safety boundary")
    lines.append("  " + forecast.safety_banner)
    return "\n".join(lines) + "\n"


def render_json(forecast: LoadForecast) -> str:
    return json.dumps(forecast.as_dict(), indent=2) + "\n"
