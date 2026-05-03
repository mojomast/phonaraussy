from __future__ import annotations

import json
from pathlib import Path
from .models import TalkBlock, VoiceBaseline, SymptomCheck


def load_plan(path: str | Path) -> tuple[VoiceBaseline, list[TalkBlock], list[SymptomCheck]]:
    data = json.loads(Path(path).read_text())
    baseline = VoiceBaseline(**data.get("baseline", {}))
    blocks = [TalkBlock.from_dict(x) for x in data.get("blocks", [])]
    symptoms = [SymptomCheck(**x) for x in data.get("symptoms", [])]
    return baseline, blocks, symptoms


def save_sample(path: str | Path) -> Path:
    target = Path(path)
    target.write_text(json.dumps(sample_plan(), indent=2))
    return target


def sample_plan() -> dict:
    return {
        "baseline": {"voice_state": "slightly_raspy", "hydration_access": True, "illness_allergy_reflux": False, "sleep_band": "ok"},
        "blocks": [
            {"title": "First-period class", "start": "08:00", "end": "08:55", "talking_fraction": 0.72, "loudness": "raised", "background_noise": "noisy", "audience_size": 28, "amplification": False, "recovery_after_minutes": 5},
            {"title": "Planning period", "start": "09:05", "end": "09:45", "talking_fraction": 0.1, "loudness": "quiet", "background_noise": "quiet", "audience_size": 1, "amplification": False, "recovery_after_minutes": 20},
            {"title": "Afternoon coaching", "start": "15:30", "end": "17:00", "talking_fraction": 0.55, "loudness": "projected", "background_noise": "very_noisy", "audience_size": 18, "amplification": False, "recovery_after_minutes": 0, "outdoor_or_large_room": True}
        ],
        "symptoms": [{"time": "17:30", "effort": 3, "hoarseness": 3, "soreness": 2, "throat_clearing": 2, "pitch_loss": True, "recovered_by_morning": False}]
    }
