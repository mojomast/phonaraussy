from __future__ import annotations

import argparse
from .app import run_tui
from .engine import analyze_day
from .render import render_json, render_report
from .storage import load_plan, save_sample


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="phonara", description="Vocal-fold physiology voice-load pacing TUI")
    sub = p.add_subparsers(dest="command")
    s = sub.add_parser("sample", help="write a sample Phonara JSON plan")
    s.add_argument("path")
    a = sub.add_parser("analyze", help="analyze a plan and print a report")
    a.add_argument("path")
    a.add_argument("--json", action="store_true")
    t = sub.add_parser("tui", help="open the terminal pacing board")
    t.add_argument("path", nargs="?")
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    cmd = args.command or "tui"
    if cmd == "sample":
        target = save_sample(args.path)
        print(f"Wrote sample Phonara plan to {target}")
        return 0
    if cmd == "analyze":
        baseline, blocks, symptoms = load_plan(args.path)
        forecast = analyze_day(baseline, blocks, symptoms)
        print(render_json(forecast) if args.json else render_report(baseline, blocks, forecast, symptoms), end="")
        return 0
    if cmd == "tui":
        return run_tui(getattr(args, "path", None))
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
