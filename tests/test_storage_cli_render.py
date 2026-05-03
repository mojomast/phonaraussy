import json
from pathlib import Path
from phonara.cli import main, build_parser
from phonara.storage import save_sample, load_plan
from phonara.engine import analyze_day
from phonara.render import render_report, render_json
from phonara.models import VoiceBaseline, TalkBlock


def test_save_and_load_sample(tmp_path):
    path = tmp_path / "plan.json"
    save_sample(path)
    baseline, blocks, symptoms = load_plan(path)
    assert baseline.voice_state.value == "slightly_raspy"
    assert len(blocks) == 3
    assert symptoms[0].hoarseness == 3


def test_cli_sample_writes_file(tmp_path, capsys):
    path = tmp_path / "plan.json"
    assert main(["sample", str(path)]) == 0
    out = capsys.readouterr().out
    assert "Wrote sample" in out
    assert path.exists()


def test_cli_analyze_text(tmp_path, capsys):
    path = tmp_path / "plan.json"
    save_sample(path)
    capsys.readouterr()
    assert main(["analyze", str(path)]) == 0
    out = capsys.readouterr().out
    assert "PHONARA VOICE-LOAD" in out
    assert "Phonation minutes" in out


def test_cli_analyze_json(tmp_path, capsys):
    path = tmp_path / "plan.json"
    save_sample(path)
    capsys.readouterr()
    assert main(["analyze", str(path), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["total_phonation_minutes"] > 0
    assert data["risk_band"]


def test_render_report_contains_timeline():
    baseline = VoiceBaseline()
    blocks = [TalkBlock("call", "09:00", "10:00", .5)]
    f = analyze_day(baseline, blocks, [])
    text = render_report(baseline, blocks, f, [])
    assert "Timeline" in text
    assert "call" in text


def test_render_json_valid():
    f = analyze_day(VoiceBaseline(), [TalkBlock("call", "09:00", "10:00", .5)], [])
    assert json.loads(render_json(f))["projected_load_score"] >= 0


def test_parser_has_tui_command():
    parser = build_parser()
    args = parser.parse_args(["tui", "plan.json"])
    assert args.command == "tui"
    assert args.path == "plan.json"


def test_default_tui_command_headless(capsys):
    # main([]) opens demo TUI; in headless pytest curses may fail and print fallback. Just ensure no parser crash.
    # Avoid invoking curses in this unit test by checking parser no-command behavior through main's command default shape indirectly.
    parser = build_parser()
    args = parser.parse_args([])
    assert args.command is None


def test_plan_json_minimal(tmp_path):
    p = tmp_path / "minimal.json"
    p.write_text(json.dumps({"baseline": {}, "blocks": [{"title":"brief","start":"08:00","end":"08:10"}], "symptoms": []}))
    baseline, blocks, symptoms = load_plan(p)
    assert blocks[0].title == "brief"
    assert symptoms == []
