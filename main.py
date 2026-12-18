import sys
import datetime
import json
import os
import time
from storage import append_csv_row
from updater import update
from history import history


SESSIONS_FILE: str = "data/sessions.csv"
ACTIVE_SESSION_FILE: str = "data/.active_session.json"
ACTIVE_SLEEP_FILE: str = "data/.active_sleep_session.json"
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


def check_for_updates() -> None:
    if (
        os.path.exists(ACTIVE_SESSION_FILE)
        or os.path.exists(ACTIVE_SLEEP_FILE)
    ):
        print('Update is postponed.')
        return
    update()


def save_active_sleep(start_at: str) -> None:
    data: str = os.path.dirname(ACTIVE_SLEEP_FILE)
    if data:
        os.makedirs(data, exist_ok=True)
    payload: dict[str, str] = {
        "start_at": start_at
    }
    with open(ACTIVE_SLEEP_FILE, "w", newline="", encoding="utf-8") as file:
        json.dump(payload, file, indent=2)


def load_active_sleep() -> str | None:
    if not os.path.exists(ACTIVE_SLEEP_FILE):
        return None
    try:
        with open(ACTIVE_SLEEP_FILE, "r", encoding="utf-8") as file:
            loaded: object = json.load(file)
            if isinstance(loaded, dict):
                start_at: object = loaded.get("start_at")  # type: ignore
                if start_at == '':
                    return None
                if not isinstance(start_at, str):
                    return None
                try:
                    datetime.datetime.fromisoformat(start_at)
                    return start_at
                except ValueError:
                    print('Invalid start_at.')
                    return None
    except (json.JSONDecodeError, OSError):
        return None
    return None


def clear_active_sleep() -> None:
    if os.path.exists(ACTIVE_SLEEP_FILE):
        os.remove(ACTIVE_SLEEP_FILE)


def load_active_session() -> dict[str, object] | None:
    if not os.path.exists(ACTIVE_SESSION_FILE):
        return None
    with open(ACTIVE_SESSION_FILE, "r", encoding="utf-8") as file:
        try:
            loaded: object = json.load(file)
            if isinstance(loaded, dict):
                start_at: object = loaded.get("start_at")  # type: ignore
                elapsed: object = loaded.get("elapsed")  # type: ignore
                is_paused: object = loaded.get("is_paused")  # type: ignore
                active_since: object = loaded.get(   # type: ignore
                    "active_since"
                )
                if start_at == '':
                    return None
                if (
                    isinstance(start_at, str)
                    and isinstance(is_paused, bool)
                    and isinstance(elapsed, int)
                    and (isinstance(active_since, str) or active_since is None)
                ):
                    return {
                        "start_at": start_at,
                        "is_paused": is_paused,
                        "elapsed": elapsed,
                        "active_since": active_since
                    }
        except (json.JSONDecodeError, OSError):
            return None
    return None


def save_active_session(
    start_at: str,
    elapsed: int,
    is_paused: bool,
    active_since: str | None = None,
) -> None:
    folder: str = os.path.dirname(ACTIVE_SESSION_FILE)
    if folder:
        os.makedirs(folder, exist_ok=True)
    payload: dict[str, str | int | bool | None] = {
        "start_at": start_at,
        "elapsed": elapsed,
        "is_paused": is_paused,
        "active_since": active_since
    }
    with open(
        ACTIVE_SESSION_FILE, "w", encoding="utf-8"
    ) as file:
        json.dump(payload, file, indent=2)


def clear_active_session() -> None:
    if os.path.exists(ACTIVE_SESSION_FILE):
        os.remove(ACTIVE_SESSION_FILE)


def start() -> None:
    active_session: dict[str, object] | None = load_active_session()
    if active_session is None:
        now_str: str = (
            datetime.datetime.now().replace(microsecond=0).isoformat()
        )
        save_active_session(
            now_str,
            elapsed=0,
            is_paused=False,
            active_since=now_str,
        )

    while True:
        try:
            session: dict[str, object] | None = load_active_session()
            if session is None:
                print()
                return
            base_elapsed: object = session["elapsed"]
            is_paused: object = session["is_paused"]
            active_since: object = session["active_since"]
            if (
                not isinstance(base_elapsed, int)
                or not isinstance(is_paused, bool)
            ):
                return
            total_sec: int = base_elapsed
            if not is_paused and isinstance(active_since, str):
                now_dt: datetime.datetime = (
                    datetime.datetime.now().replace(microsecond=0)
                )
                active_dt: datetime.datetime = (
                    datetime.datetime.fromisoformat(active_since)
                )
                total_sec += max(
                    0, int((now_dt - active_dt).total_seconds())
                )
            formatted: datetime.timedelta = datetime.timedelta(
                seconds=total_sec
            )
            status: str = " [PAUSED]" if is_paused else ""
            pad: str = "          " if not is_paused else ""
            print(f"\rFocus: {formatted}{status}{pad}", end="", flush=True)
            time.sleep(1)
        except KeyboardInterrupt:
            print()
            return


def pause() -> None:
    active_session: dict[str, object] | None = load_active_session()
    if active_session is None:
        print('No session is active.')
        return
    start_at: object = active_session["start_at"]
    if not isinstance(start_at, str):
        return
    elapsed_value: object = active_session["elapsed"]
    if not isinstance(elapsed_value, int):
        return
    is_paused: object = active_session["is_paused"]
    active_since: object = active_session["active_since"]
    now_dt: datetime.datetime = datetime.datetime.now().replace(microsecond=0)
    if is_paused is False:
        if not isinstance(active_since, str):
            return
        active_dt: datetime.datetime = datetime.datetime.fromisoformat(
            active_since
        )
        elapsed_value += (
            max(0, int((now_dt - active_dt).total_seconds()))
        )
        is_paused = True
        active_since = None
        save_active_session(start_at, elapsed_value, is_paused, active_since)
        print('Pause.')
        return
    if is_paused is True:
        active_since = now_dt.isoformat()
        is_paused = False
        save_active_session(start_at, elapsed_value, is_paused, active_since)
        print('Resume.')
        start()
        return
    return


def stop() -> None:
    active_session: dict[str, object] | None = load_active_session()
    if active_session is None:
        print('No session is active.')
        return
    start: object = active_session["start_at"]
    if not isinstance(start, str):
        return
    start_at: datetime.datetime = (
        datetime.datetime.fromisoformat(start)
    )
    end_at: datetime.datetime = (
        datetime.datetime.now().replace(microsecond=0)
    )
    active_since: object = active_session["active_since"]
    elapsed: object = active_session["elapsed"]
    is_paused: object = active_session["is_paused"]
    if not isinstance(elapsed, int):
        return
    if is_paused is True:
        duration: int = elapsed
    elif is_paused is False:
        if not isinstance(active_since, str):
            return
        active_dt: datetime.datetime = (
                datetime.datetime.fromisoformat(active_since)
            )
        duration = max(
            0,
            elapsed + int((end_at - active_dt).total_seconds()),
        )
    else:
        return
    distractions: int | str | None = ask_optional_int(
        'Number of distractions (0-None, Enter to skip): ', 0, None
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
    check_for_updates()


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
    print('Доброе утро, Король!!')
    start_at = load_active_sleep()
    if start_at is None:
        start_at: str | None = ask_datetime(
            'Start at (YYYY-MM-DDTHH:MM): ', allow_empty=False
        )
    if start_at is None:
        return
    print(start_at)
    end_at: str | None = ask_datetime(
        'End at (YYYY-MM-DDTHH:MM, Enter for now): ', allow_empty=True
    )
    if end_at is None:
        return
    if end_at == '':
        end_at = datetime.datetime.now().isoformat(timespec="minutes")
    start_dt: datetime.datetime = datetime.datetime.fromisoformat(start_at)
    end_dt: datetime.datetime = datetime.datetime.fromisoformat(end_at)
    if end_dt <= start_dt:
        print('End time must be after start time!')
        return
    duration: int = int((end_dt - start_dt).total_seconds())
    duration_hours: int = duration // 3600
    duration_minutes: int = duration % 3600 // 60
    print(f'Sleep duration: {duration_hours}h {duration_minutes}m ')
    wake_state: int | str | None = ask_optional_int(
        'Wake state (1-10, Enter to skip): ', 1, 10
    )
    if wake_state is None:
        return
    row: list[str | float | int] = [start_at, end_at, wake_state]
    append_csv_row(SLEEP_FILE, SLEEP_HEADERS, row)
    clear_active_sleep()
    print(f'{start_at} - saved')
    check_for_updates()


def log_evening() -> None:
    if load_active_sleep():
        print('Bedtime already registered.')
        return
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
    bedtime: str | None = ask_datetime(
        'Bedtime at (YYYY-MM-DDTHH:MM, Enter for now): ', allow_empty=True
    )
    if bedtime is None:
        return
    if bedtime == '':
        bedtime = datetime.datetime.now().isoformat(timespec="minutes")
    save_active_sleep(bedtime)
    row: list[str | float | int] = (
        [entry_date, focus_hours, evening_state]
    )
    try:
        append_csv_row(EVENING_FILE, EVENING_HEADERS, row)
    except OSError:
        clear_active_sleep()
        print('Failed to save evening data. Bedtime registration cancelled.')
    else:
        print(f'{entry_date} - saved')


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(
            'Usage: python main.py '
            '<start|stop|pause|sleep|evening|history|update>'
        )
    elif sys.argv[1] == "sleep":
        log_sleep()
    elif sys.argv[1] == "evening":
        log_evening()
    elif sys.argv[1] == "start":
        start()
    elif sys.argv[1] == "stop":
        stop()
    elif sys.argv[1] == "pause":
        pause()
    elif sys.argv[1] == "history":
        history()
    elif sys.argv[1] == "update":
        check_for_updates()
    else:
        print(f"Unknown command: {sys.argv[1]}")
