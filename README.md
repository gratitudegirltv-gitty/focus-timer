# Focus Timer

A terminal Pomodoro timer with an ASCII progress bar and session logging.

## Features

- 25-minute work sessions with 5-minute short breaks and 15-minute long breaks
- Live ASCII progress bar and countdown
- Logs every session to `~/.focus_timer_log.json`
- Session stats: today's pomodoros and all-time totals

## Usage

```bash
python3 timer.py
```

At the task prompt:

| Input | Action |
|-------|--------|
| Any text | Start a 25-minute focus session |
| `s` | Show session stats |
| `q` | Quit |
| `Ctrl+C` | Skip the current timer |

## Session Log

Sessions are saved to `~/.focus_timer_log.json`. Each entry records the date, time, task name, duration, and type (`work` or `break`).

## Requirements

Python 3.6+ — no external dependencies.
