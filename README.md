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

Enter the number of distractions or press Enter to skip it. Open `data/sessions.csv` to find your first session.

## Commands

Run these commands from the repository folder.

| Command | What it does |
| --- | --- |
| `python main.py start` | Starts a focus session or displays the timer for the current session. |
| `python main.py pause` | Pauses an active session. Run it again to resume. Paused time is excluded from the saved duration. |
| `python main.py stop` | Ends and saves the current focus session. |
| `python main.py evening` | Logs your evening entry and stores your bedtime for the next `sleep` command. |
| `python main.py sleep` | Logs your wake-up time and displays how long you slept. |
| `python main.py update` | Checks for updates on demand. |

## Updates

After `stop` or `sleep` saves a session, the tracker automatically checks GitHub for updates on the `stable` branch. It skips the check while a focus session is running or paused, or a sleep session is open.

Git downloads available changes automatically. If the update can be applied, the tracker asks `Install update? [y/N]:`

- Type `y` or `yes` and press Enter to install. The tracker applies the update automatically. Your next command uses the new version.
- Press Enter or type `n` to keep your current version. You can wait for the next automatic check or run `python main.py update` later.

If GitHub is unreachable, your session is already saved locally. You can keep logging offline.

## Log an evening and a night's sleep

At bedtime, run `python main.py evening`. Press Enter to use today's date. Enter your focus hours (decimals such as `1.5` are accepted) and an evening rating from 1 to 10, or skip either field with Enter. Press Enter at the bedtime prompt to use the current time.

After waking up, run `python main.py sleep`. The tracker uses the saved bedtime if available. Otherwise, it asks you to enter one. Press Enter to use the current wake-up time. The wake-up rating from 1 to 10 is optional.

When entering a time manually, use `YYYY-MM-DDTHH:MM`, for example `2026-12-13T23:30`.

## Local data

The tracker creates `data/` as needed. The folder is ignored by Git, so each installation keeps its own logs.

- `data/sessions.csv` stores completed focus sessions.
- `data/evening.csv` stores evening entries.
- `data/sleep_sessions.csv` stores sleep sessions.
