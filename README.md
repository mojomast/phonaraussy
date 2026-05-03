# Phonara

Phonara is a Python TUI voice-load pacing planner based on vocal-fold physiology and occupational voice hygiene. It helps teachers, tutors, coaches, call-center workers, streamers, parents, singers-in-training, and other heavy voice users plan talk-heavy days before hoarseness becomes the first warning sign.

Phonara does **not** record audio, transcribe speech, diagnose disease, or send data to a cloud service. It estimates a conservative voice-load budget from planned talk blocks, loudness, background noise, amplification, recovery windows, baseline voice state, and symptom checks.

## Install

```bash
git clone https://github.com/mojomast/phonaraussy.git
cd phonaraussy
python3 -m venv .venv
. .venv/bin/activate
pip install -e .
```

## Usage

Create a sample local plan:

```bash
phonara sample teacher-day.json
```

Analyze it as a clinician-ready plain-text board:

```bash
phonara analyze teacher-day.json
```

Emit machine-readable output:

```bash
phonara analyze teacher-day.json --json
```

Open the terminal UI pacing board:

```bash
phonara tui teacher-day.json
# or, for the built-in demo
python -m phonara
```

In non-TTY/headless environments, the TUI falls back to printing the same board as text.

## Plan format

```json
{
  "baseline": {
    "voice_state": "slightly_raspy",
    "hydration_access": true,
    "illness_allergy_reflux": false,
    "sleep_band": "ok"
  },
  "blocks": [
    {
      "title": "First-period class",
      "start": "08:00",
      "end": "08:55",
      "talking_fraction": 0.72,
      "loudness": "raised",
      "background_noise": "noisy",
      "audience_size": 28,
      "amplification": false,
      "recovery_after_minutes": 5
    }
  ],
  "symptoms": [
    {"time": "17:30", "effort": 3, "hoarseness": 3, "soreness": 2, "throat_clearing": 2, "pitch_loss": true, "recovered_by_morning": false}
  ]
}
```

## What the score means

The projected load score is a heuristic, not a medical measurement. It combines:

- estimated phonation minutes (`duration × talking_fraction`)
- loudness/projection factor
- background-noise compensation factor
- audience/room pressure
- amplification as a load reducer
- illness, reflux, allergy, hydration, sleep, and clinician restriction modifiers
- missing vocal-nap/recovery windows
- symptom stacking and next-morning recovery

Risk bands are `green`, `moderate`, `high`, `redesign-day`, and `stop-and-escalate`. Persistent, severe, unexplained, or worrying symptoms route to professional guidance instead of optimization.

## Architecture

- `phonara.models` — baseline, talk-block, symptom dataclasses and factor tables
- `phonara.engine` — load scoring, recovery-gap detection, intervention ladder, escalation boundaries
- `phonara.storage` — local JSON plan loading and sample generation
- `phonara.render` — text and JSON reporting
- `phonara.app` — curses-based TUI with headless fallback
- `phonara.cli` — `sample`, `analyze`, and `tui` commands

## Test

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e . pytest
pytest tests/ -q
```

## Safety boundary

Phonara is an educational planning aid, not a diagnostic tool. It does not diagnose nodules, reflux, infection, polyps, cysts, or any voice disorder. Seek medical or speech-language professional guidance for persistent hoarseness, pain, breathing/swallowing issues, blood, neck mass, post-surgery constraints, professional voice injury, or personal concern.
