from __future__ import annotations

import curses
from pathlib import Path
from .engine import analyze_day
from .render import render_report
from .storage import load_plan, sample_plan
from .models import VoiceBaseline, TalkBlock, SymptomCheck


def run_tui(plan_path: str | None = None) -> int:
    if plan_path:
        baseline, blocks, symptoms = load_plan(plan_path)
    else:
        data = sample_plan()
        baseline = VoiceBaseline(**data["baseline"])
        blocks = [TalkBlock.from_dict(x) for x in data["blocks"]]
        symptoms = [SymptomCheck(**x) for x in data["symptoms"]]
    report = render_report(baseline, blocks, analyze_day(baseline, blocks, symptoms), symptoms)
    try:
        return curses.wrapper(_draw, report)
    except curses.error:
        print(report)
        return 0


def _draw(stdscr, report: str) -> int:
    curses.curs_set(0)
    lines = report.splitlines()
    offset = 0
    while True:
        stdscr.erase()
        h, w = stdscr.getmaxyx()
        title = " Phonara TUI — voice-load pacing (q quit, ↑/↓ scroll) "
        stdscr.addstr(0, 0, title[:max(0, w-1)], curses.A_REVERSE)
        for i, line in enumerate(lines[offset:offset + h - 2], start=1):
            attr = curses.A_BOLD if "REDESIGN" in line or "STOP" in line else curses.A_NORMAL
            stdscr.addstr(i, 0, line[:max(0, w-1)], attr)
        key = stdscr.getch()
        if key in (ord('q'), 27):
            return 0
        if key in (curses.KEY_DOWN, ord('j')) and offset < max(0, len(lines)-1):
            offset += 1
        if key in (curses.KEY_UP, ord('k')) and offset > 0:
            offset -= 1
