import sys
import datetime
from storage import append_csv_row


MORNING_FILE: str = "data/morning.csv"
EVENING_FILE: str = "data/evening.csv"
MORNING_HEADERS: list[str] = (
    ["date", "sleep_hours", "wake_time", "morning_state"]
)
EVENING_HEADERS: list[str] = (
    ["date", "focus_hours", "distractions", "evening_state"]
)


def ask_date() -> str | None:
    entry_date: str = input('Date (YYYY-MM-DD, Enter for today): ').strip()
    if not entry_date:
        return datetime.date.today().isoformat()
    try:
        parsed: str = datetime.date.fromisoformat(entry_date).isoformat()
        return parsed
    except ValueError:
        print('Invalid date format! Use YYYY-MM-DD.')
        return None


def log_morning() -> None:
    entry_date: str | None = ask_date()
    if entry_date is None:
        return
    sleep_hours: float = float(input('Sleep hours: '))
    wakeup_time: str = input('Wake up time: ').strip()
    morning_state: int = int(input('Morning state: '))
    if morning_state < 1 or morning_state > 10:
        print('Invalid morning state input!')
        return
    row: list[str | float | int] = (
        [entry_date, sleep_hours, wakeup_time, morning_state]
    )
    append_csv_row(MORNING_FILE, MORNING_HEADERS, row)
    print(f'{entry_date} - saved')


def log_evening() -> None:
    entry_date: str | None = ask_date()
    if entry_date is None:
        return
    focus_hours: float = float(input('Focus hours: '))
    distractions: int = int(input('Distractions: '))
    evening_state: int = int(input('Evening state: '))
    if evening_state < 1 or evening_state > 10:
        print('Invalid evening state input!')
        return
    row: list[str | float | int] = (
        [entry_date, focus_hours, distractions, evening_state]
    )
    append_csv_row(EVENING_FILE, EVENING_HEADERS, row)
    print(f'{entry_date} - saved')


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Usage: python main.py <morning|evening>')
    elif sys.argv[1] == "morning":
        log_morning()
    elif sys.argv[1] == "evening":
        log_evening()
    else:
        print(f"Unknown command: {sys.argv[1]}")
