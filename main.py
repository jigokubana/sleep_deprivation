import sys
import datetime
import json
import os
import time
from storage import append_csv_row


SESSIONS_FILE: str = "data/sessions.csv"
ACTIVE_SESSION_FILE: str = "data/.active_session.json"
SESSION_HEADERS: list[str] = (
    ["start_at", "end_at", "duration", "distractions"]
)
SLEEP_FILE: str = "data/sleep_sessions.csv"
EVENING_FILE: str = "data/evening.csv"
SLEEP_HEADERS: list[str] = (
    ["start_at", "end_at", "wake_state"]
)
EVENING_HEADERS: list[str] = (
    ["date", "focus_hours", "evening_state"]
)


def load_active_session() -> str | None:
    if not os.path.exists(ACTIVE_SESSION_FILE):
        return None
    with open(ACTIVE_SESSION_FILE, "r", encoding="utf-8") as file:
        try:
            loaded: object = json.load(file)
            if isinstance(loaded, dict):
                start_at: object = loaded.get("start_at")  # type: ignore
                if start_at == '':
                    return None
                if isinstance(start_at, str):
                    return start_at
        except (json.JSONDecodeError, OSError):
            return None
    return None


def save_active_session(start_at: str) -> None:
    folder: str = os.path.dirname(ACTIVE_SESSION_FILE)
    if folder:
        os.makedirs(folder, exist_ok=True)
    payload: dict[str, str] = {"start_at": start_at}
    with open(
        ACTIVE_SESSION_FILE, "w", encoding="utf-8"
    ) as file:
        json.dump(payload, file, indent=2)


def clear_active_session() -> None:
    if os.path.exists(ACTIVE_SESSION_FILE):
        os.remove(ACTIVE_SESSION_FILE)


def start() -> None:
    start_dt: datetime.datetime = (
        datetime.datetime.now().replace(microsecond=0)
    )
    save_active_session(start_dt.isoformat())
    while True:
        try:
            time.sleep(1)
            now_dt: datetime.datetime = (
                datetime.datetime.now().replace(microsecond=0)
            )
            elapsed: datetime.timedelta = now_dt - start_dt
            print(f'\rFocus: {elapsed}', end="", flush=True)
        except KeyboardInterrupt:
            print()
            return None


def stop() -> None:
    start: str | None = load_active_session()
    if start is None or start == '':
        print('No session is active.')
        return
    start_at: datetime.datetime = (
        datetime.datetime.fromisoformat(start)
    )
    end_at: datetime.datetime = (
        datetime.datetime.now().replace(microsecond=0)
    )
    duration: datetime.timedelta = end_at - start_at
    distractions: int | str | None = ask_optional_int(
        'Number of distractions (1-10, Enter to skip): ', 0, 10
    )
    distractions_val: str = (
        "" if distractions is None else str(distractions)
    )
    row: list[str] = [
        start_at.isoformat(),
        end_at.isoformat(),
        str(duration),
        distractions_val,
    ]
    append_csv_row(SESSIONS_FILE, SESSION_HEADERS, row)
    print(f'{start_at} - saved')
    clear_active_session()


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


def ask_datetime(prompt: str, allow_empty: bool = False) -> str | None:
    raw: str = input(prompt).strip()
    if not raw:
        if allow_empty:
            return ''
        print('Datetime is required!')
        return None
    try:
        parsed: datetime.datetime = datetime.datetime.strptime(
            raw, "%Y-%m-%dT%H:%M"
        )
        return parsed.strftime("%Y-%m-%dT%H:%M")
    except ValueError:
        print('Invalid format! Use YYYY-MM-DDTHH:MM')
        return None


def ask_optional_int(
    prompt: str,
    min_val: int | None = None,
    max_val: int | None = None,
) -> int | str | None:
    raw: str = input(prompt).strip()
    if raw == '':
        return ''
    try:
        val: int = int(raw)
        if min_val is not None and val < min_val:
            print(f'Value must be >= {min_val}!')
            return None
        if max_val is not None and val > max_val:
            print(f'Value must be <= {max_val}!')
            return None
        return val
    except ValueError:
        print('Invalid value.')
        return None


def ask_optional_float(
    prompt: str,
    min_val: float | None = None,
) -> float | str | None:
    raw: str = input(prompt).strip()
    if raw == '':
        return ''
    try:
        val: float = float(raw)
        if min_val is not None and val < min_val:
            print(f'Value must be >= {min_val}!')
            return None
        return val
    except ValueError:
        print('Invalid value.')
        return None


def log_sleep() -> None:
    start_at: str | None = ask_datetime('Start at (YYYY-MM-DDTHH:MM): ')
    if start_at is None:
        return
    end_at: str | None = ask_datetime(
        'End at (YYYY-MM-DDTHH:MM, Enter to skip): ', allow_empty=True
    )
    if end_at is None:
        return
    if end_at != '':
        start_dt: datetime.datetime = datetime.datetime.fromisoformat(start_at)
        end_dt: datetime.datetime = datetime.datetime.fromisoformat(end_at)
        if end_dt <= start_dt:
            print('End time must be after start time!')
            return
        duration: float = (end_dt - start_dt).total_seconds() / 3600
        print(f'Sleep duration: {duration:.2f} h')
    wake_state: int | str | None = ask_optional_int(
        'Wake state (1-10, Enter to skip): ', 1, 10
    )
    if wake_state is None:
        return
    row: list[str | float | int] = [start_at, end_at, wake_state]
    append_csv_row(SLEEP_FILE, SLEEP_HEADERS, row)
    print(f'{start_at} - saved')


def log_evening() -> None:
    entry_date: str | None = ask_date()
    if entry_date is None:
        return
    focus_hours: float | str | None = ask_optional_float(
        'Focus time (In hours, Enter to skip): ', 0.0
    )
    if focus_hours is None:
        return
    evening_state: int | str | None = ask_optional_int(
        'Evening state (1-10, Enter to skip): ', 1, 10
    )
    if evening_state is None:
        return
    row: list[str | float | int] = (
        [entry_date, focus_hours, evening_state]
    )
    append_csv_row(EVENING_FILE, EVENING_HEADERS, row)
    print(f'{entry_date} - saved')


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Usage: python main.py <start|stop|sleep|evening>')
    elif sys.argv[1] == "sleep":
        log_sleep()
    elif sys.argv[1] == "evening":
        log_evening()
    elif sys.argv[1] == "start":
        start()
    elif sys.argv[1] == "stop":
        stop()
    else:
        print(f"Unknown command: {sys.argv[1]}")
