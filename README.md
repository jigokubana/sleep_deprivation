# Sleep Deprivation

A Python CLI for tracking focus sessions and sleep.

## Quick start

Install Git and Python 3.10 or later. The tracker uses the Python standard library.

```bash
git clone -b stable https://github.com/jigokubana/sleep_deprivation.git
cd sleep_deprivation
python main.py start
```

The timer updates every second. Press **Ctrl+C** to return to the terminal while the session keeps running. Then save it:

```bash
python main.py stop
```

The tracker counts each pause as a distraction automatically. Completed sessions are saved in `data/telemetry.db`, and `stop` displays the total focus duration.

## Commands

Run these commands from the repository folder.

| Command | What it does |
| --- | --- |
| `python main.py start` | Starts a focus session or displays the timer for the current session. |
| `python main.py pause` | Pauses an active session. Run it again to resume. Paused time is excluded from the saved duration. |
| `python main.py stop` | Ends and saves the current focus session. |
| `python main.py evening` | Logs your evening entry and stores your bedtime for the next `sleep` command. |
| `python main.py sleep` | Logs your wake-up time and displays how long you slept. |
| `python main.py history` | Displays the five most recent sleep sessions. |
| `python main.py update` | Checks for updates on demand. |

## Updates

After `stop` or `sleep` saves a session, the tracker automatically checks GitHub for updates on the `stable` branch. It skips the check while a focus session is running or paused, or a sleep session is open.

Git downloads available changes automatically. If the update can be applied, the tracker asks `Install update? [y/N]:`

- Type `y` or `yes` and press Enter to install. The tracker applies the update automatically. Your next command uses the new version.
- Press Enter or type `n` to keep your current version. You can wait for the next automatic check or run `python main.py update` later.

If GitHub is unreachable, your session is already saved locally. You can keep logging offline.

## Log an evening and a night's sleep

At bedtime, stop any active focus session and run `python main.py evening`. The tracker calculates focus hours from your last recorded wake-up time to the current bedtime, including sessions across midnight. You can enter additional untracked focus hours (decimals such as `1.5` are accepted). If there is no recorded wake-up time, you can enter your total focus hours manually. An evening rating from 1 to 5 is optional. Press Enter to skip either input.

After waking up, run `python main.py sleep`. The tracker uses the saved bedtime and records your current wake-up time automatically. If there is no saved bedtime, it asks you to enter one.

When entering a time manually, use `YYYY-MM-DDTHH:MM`, for example `2026-12-13T23:30`.

## Local data

The tracker creates `data/` as needed. The folder is ignored by Git, so each installation keeps its own logs.

- `data/telemetry.db` stores completed focus sessions, sleep sessions, and evening entries in SQLite.
- Active focus and sleep sessions are kept in local JSON files.

On the first launch after updating from a CSV-based version, the tracker imports existing CSV logs automatically. Each successful import is recorded so it is only applied once. If an import fails, the command stops and the CSV files remain available for correction and retry. Existing CSV files are kept as backups. New completed sessions are stored in SQLite.
