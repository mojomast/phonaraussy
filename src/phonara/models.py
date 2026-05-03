from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class VoiceState(str, Enum):
    NORMAL = "normal"
    RASPY = "slightly_raspy"
    SORE = "sore_throat"
    RECOVERING = "recovering_illness"
    RESTRICTED = "clinician_restricted"


LOUDNESS_FACTORS = {"quiet": 0.75, "normal": 1.0, "raised": 1.35, "projected": 1.75, "shouting": 2.35}
NOISE_FACTORS = {"quiet": 0.9, "moderate": 1.0, "noisy": 1.25, "very_noisy": 1.55}
BASELINE_FACTORS = {VoiceState.NORMAL: 1.0, VoiceState.RASPY: 1.25, VoiceState.SORE: 1.45, VoiceState.RECOVERING: 1.35, VoiceState.RESTRICTED: 1.8}


@dataclass
class VoiceBaseline:
    voice_state: VoiceState | str = VoiceState.NORMAL
    hydration_access: bool = True
    illness_allergy_reflux: bool = False
    sleep_band: str = "ok"
    clinician_constraints: str = ""
    red_flags: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not isinstance(self.voice_state, VoiceState):
            self.voice_state = VoiceState(str(self.voice_state))

    @property
    def risk_factor(self) -> float:
        factor = BASELINE_FACTORS[self.voice_state]
        if self.illness_allergy_reflux:
            factor *= 1.18
        if not self.hydration_access:
            factor *= 1.08
        if self.sleep_band == "poor":
            factor *= 1.08
        if self.clinician_constraints:
            factor *= 1.25
        return round(factor, 3)


@dataclass
class TalkBlock:
    title: str
    start: str
    end: str
    talking_fraction: float = 0.5
    loudness: str = "normal"
    background_noise: str = "moderate"
    audience_size: int = 1
    amplification: bool = False
    recovery_after_minutes: int = 0
    outdoor_or_large_room: bool = False

    def duration_minutes(self) -> int:
        def parse(t: str) -> datetime:
            return datetime.strptime(t, "%H:%M")
        start, end = parse(self.start), parse(self.end)
        minutes = int((end - start).total_seconds() // 60)
        if minutes < 0:
            minutes += 24 * 60
        return minutes

    def phonation_minutes(self) -> float:
        return round(max(0, self.duration_minutes()) * min(max(self.talking_fraction, 0.0), 1.0), 2)

    def load_score(self, baseline: VoiceBaseline) -> float:
        loud = LOUDNESS_FACTORS.get(self.loudness, 1.0)
        noise = NOISE_FACTORS.get(self.background_noise, 1.0)
        amp = 0.78 if self.amplification else 1.0
        room = 1.12 if self.outdoor_or_large_room else 1.0
        audience = 1.0 + min(max(self.audience_size - 1, 0), 80) / 500.0
        continuous = 1.15 if self.duration_minutes() >= 75 and self.recovery_after_minutes < 10 else 1.0
        return round(self.phonation_minutes() * loud * noise * amp * room * audience * continuous * baseline.risk_factor, 2)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TalkBlock":
        return cls(**data)


@dataclass
class SymptomCheck:
    time: str
    effort: int = 0
    hoarseness: int = 0
    soreness: int = 0
    throat_clearing: int = 0
    pitch_loss: bool = False
    recovered_by_morning: bool = True

    @property
    def severity(self) -> int:
        return self.effort + self.hoarseness + self.soreness + self.throat_clearing + (2 if self.pitch_loss else 0) + (3 if not self.recovered_by_morning else 0)
