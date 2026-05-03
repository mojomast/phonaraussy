import json
from phonara.models import VoiceBaseline, TalkBlock, SymptomCheck, VoiceState
from phonara.engine import analyze_day, intervention_ladder, escalation_note, find_recovery_gaps, risk_band


def test_block_duration_and_phonation_minutes():
    b = TalkBlock("class", "08:00", "09:00", 0.5)
    assert b.duration_minutes() == 60
    assert b.phonation_minutes() == 30


def test_overnight_duration():
    assert TalkBlock("event", "23:30", "00:30", 1).duration_minutes() == 60


def test_projection_over_noise_raises_score():
    base = VoiceBaseline()
    quiet = TalkBlock("quiet", "08:00", "09:00", .5, "normal", "quiet")
    loud = TalkBlock("loud", "08:00", "09:00", .5, "projected", "very_noisy")
    assert loud.load_score(base) > quiet.load_score(base) * 2


def test_amplification_lowers_score():
    base = VoiceBaseline()
    no_mic = TalkBlock("coach", "15:00", "16:00", .8, "projected", "noisy", 20, False)
    mic = TalkBlock("coach", "15:00", "16:00", .8, "projected", "noisy", 20, True)
    assert mic.load_score(base) < no_mic.load_score(base)


def test_baseline_raspy_increases_factor():
    assert VoiceBaseline("slightly_raspy").risk_factor > VoiceBaseline("normal").risk_factor


def test_recovery_gap_detection():
    blocks = [TalkBlock("a", "08:00", "09:00", .8, recovery_after_minutes=0), TalkBlock("b", "10:00", "10:30", .2, recovery_after_minutes=20)]
    assert find_recovery_gaps(blocks) == 1


def test_intervention_ladder_mentions_microphone():
    ideas = intervention_ladder(TalkBlock("assembly", "09:00", "10:00", .9, "projected", "noisy", 80, False))
    assert any("microphone" in x or "amplifier" in x for x in ideas)


def test_analyze_day_high_risk_block():
    base = VoiceBaseline("recovering_illness")
    blocks = [TalkBlock("coaching", "15:00", "17:00", .8, "projected", "very_noisy", 20, False, 0, True)]
    f = analyze_day(base, blocks, [])
    assert "coaching" in f.high_risk_blocks
    assert f.risk_band in {"high", "redesign-day", "stop-and-escalate"}


def test_green_mixed_day():
    f = analyze_day(VoiceBaseline(), [TalkBlock("quiet chat", "10:00", "10:20", .3, "quiet", "quiet", 1, False, 30)], [])
    assert f.risk_band == "green"


def test_symptom_stacking_changes_band():
    symptoms = [SymptomCheck("17:00", 3, 3, 2, 2, True, False)]
    assert risk_band(20, VoiceBaseline(), symptoms) in {"high", "redesign-day"}


def test_red_flags_stop():
    assert risk_band(1, VoiceBaseline(red_flags=["breathing difficulty"]), []) == "stop-and-escalate"


def test_escalation_note_no_diagnosis():
    note = escalation_note(VoiceBaseline(), [])
    assert "No medical diagnosis" in note


def test_persistent_hoarseness_note():
    note = escalation_note(VoiceBaseline(), [SymptomCheck("am", hoarseness=4, recovered_by_morning=False)])
    assert "professional" in note or "doctor" in note


def test_forecast_dict_has_domain_fields():
    f = analyze_day(VoiceBaseline(), [TalkBlock("call", "12:00", "13:00", .9)], [])
    data = f.as_dict()
    assert "total_phonation_minutes" in data
    assert "recovery_gap_count" in data


def test_voice_state_enum_coerces():
    assert VoiceBaseline("normal").voice_state is VoiceState.NORMAL


def test_audience_size_increases_load():
    b1 = TalkBlock("one", "08:00", "09:00", .5, audience_size=1)
    b2 = TalkBlock("many", "08:00", "09:00", .5, audience_size=50)
    assert b2.load_score(VoiceBaseline()) > b1.load_score(VoiceBaseline())
