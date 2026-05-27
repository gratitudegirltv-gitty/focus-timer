#!/usr/bin/env python3
"""Focus Timer — terminal Pomodoro with ASCII progress, session log, and stats."""

import time
import os
import sys
import json
import signal
from datetime import datetime, date
from pathlib import Path

# ── Config ────────────────────────────────────────────────────────────────────
WORK_MIN = 25
SHORT_BREAK_MIN = 5
LONG_BREAK_MIN = 15
SESSIONS_BEFORE_LONG = 4
LOG_FILE = Path.home() / ".focus_timer_log.json"

# ── Colors ────────────────────────────────────────────────────────────────────
R = "\033[0m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BOLD = "\033[1m"
DIM = "\033[2m"

# ── State ─────────────────────────────────────────────────────────────────────
interrupted = False

def handle_sigint(sig, frame):
    global interrupted
    interrupted = True

signal.signal(signal.SIGINT, handle_sigint)

# ── Log helpers ───────────────────────────────────────────────────────────────
def load_log():
    if LOG_FILE.exists():
        try:
            return json.loads(LOG_FILE.read_text())
        except Exception:
            pass
    return []

def save_log(entries):
    LOG_FILE.write_text(json.dumps(entries, indent=2))

def log_session(task, duration_min, kind):
    entries = load_log()
    entries.append({
        "date": date.today().isoformat(),
        "time": datetime.now().strftime("%H:%M"),
        "task": task,
        "minutes": duration_min,
        "kind": kind,
    })
    save_log(entries)

# ── Display helpers ───────────────────────────────────────────────────────────
def clear():
    os.system("clear")

def bar(elapsed, total, width=40):
    filled = int(width * elapsed / total)
    pct = int(100 * elapsed / total)
    blocks = "█" * filled + "░" * (width - filled)
    return f"[{blocks}] {pct:3d}%"

def fmt_time(seconds):
    m, s = divmod(int(seconds), 60)
    return f"{m:02d}:{s:02d}"

def header(title, color=CYAN):
    w = 54
    print(f"\n{color}{BOLD}{'─' * w}{R}")
    print(f"{color}{BOLD}  {title}{R}")
    print(f"{color}{BOLD}{'─' * w}{R}\n")

# ── Core timer ────────────────────────────────────────────────────────────────
def run_timer(label, minutes, color, task_name=""):
    global interrupted
    interrupted = False
    total = minutes * 60
    start = time.time()

    while True:
        elapsed = time.time() - start
        remaining = total - elapsed

        if remaining <= 0 or interrupted:
            break

        clear()
        header(label, color)
        if task_name:
            print(f"  {DIM}Task:{R} {task_name}\n")
        print(f"  {color}{fmt_time(remaining)}{R}  remaining\n")
        print(f"  {bar(elapsed, total)}\n")
        print(f"  {DIM}Press Ctrl+C to skip / quit{R}")
        time.sleep(1)

    clear()
    return not interrupted  # True = completed naturally

# ── Stats view ────────────────────────────────────────────────────────────────
def show_stats():
    entries = load_log()
    if not entries:
        print(f"\n  {DIM}No sessions logged yet.{R}\n")
        return

    today_str = date.today().isoformat()
    today = [e for e in entries if e["date"] == today_str]
    work_entries = [e for e in entries if e["kind"] == "work"]
    today_work = [e for e in today if e["kind"] == "work"]

    clear()
    header("Session Stats", YELLOW)
    print(f"  Today:       {GREEN}{len(today_work)} pomodoros{R}  ({sum(e['minutes'] for e in today_work)} min)")
    print(f"  All-time:    {GREEN}{len(work_entries)} pomodoros{R}  ({sum(e['minutes'] for e in work_entries)} min)")

    if today_work:
        print(f"\n  {BOLD}Today's sessions:{R}")
        for e in today_work[-8:]:
            print(f"    {DIM}{e['time']}{R}  {e['task'][:38]}")
    print()
    input(f"  {DIM}Press Enter to continue…{R}")

# ── Main loop ─────────────────────────────────────────────────────────────────
def main():
    session_count = 0

    clear()
    header("Focus Timer", CYAN)
    print(f"  {BOLD}Pomodoro:{R} {WORK_MIN}m work · {SHORT_BREAK_MIN}m break · {LONG_BREAK_MIN}m long break\n")
    print(f"  Commands during task prompt:")
    print(f"    {CYAN}s{R}  — show stats")
    print(f"    {CYAN}q{R}  — quit")
    print()

    while True:
        # Prompt for task
        print(f"  {BOLD}What are you working on?{R}")
        print(f"  {DIM}(or 's' for stats, 'q' to quit){R}")
        try:
            task = input(f"  > ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if task.lower() == "q":
            break
        if task.lower() == "s":
            show_stats()
            clear()
            header("Focus Timer", CYAN)
            continue
        if not task:
            task = "Deep work"

        # Work session
        label = f"Focus — Session {session_count + 1}  ({WORK_MIN}m)"
        completed = run_timer(label, WORK_MIN, GREEN, task)

        if completed:
            session_count += 1
            log_session(task, WORK_MIN, "work")
            clear()
            header("Session complete!", GREEN)
            print(f"  {GREEN}✓{R} Logged: {task}\n")
            print(f"  Total today: {len([e for e in load_log() if e['date'] == date.today().isoformat() and e['kind'] == 'work'])} pomodoros\n")
            input(f"  {DIM}Press Enter to start your break…{R}")

            # Pick break length
            if session_count % SESSIONS_BEFORE_LONG == 0:
                bkind, bmin = "Long break", LONG_BREAK_MIN
                bcolor = YELLOW
            else:
                bkind, bmin = "Short break", SHORT_BREAK_MIN
                bcolor = CYAN

            run_timer(bkind, bmin, bcolor)
            log_session("break", bmin, "break")
        else:
            clear()
            header("Session skipped", YELLOW)

        clear()
        header("Focus Timer", CYAN)

    clear()
    print(f"\n  {GREEN}Good work! See you next time.{R}\n")

if __name__ == "__main__":
    main()
