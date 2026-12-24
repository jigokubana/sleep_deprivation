import sys
import datetime
import json
import os
import time
from updater import update
from history import history
from init_db import create_tables, run_migrations
import sqlite3


ACTIVE_SESSION_FILE: str = "data/.active_session.json"
ACTIVE_SLEEP_FILE: str = "data/.active_sleep_session.json"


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


def undo() -> str | None:
    if os.path.exists(ACTIVE_SLEEP_FILE):
        try:
            connection = create_tables()
        except sqlite3.Error as error:
            print(error)
            return
        try:
            bedtime: str | None = load_active_sleep()
            if not bedtime:
                return
            cursor = connection.execute("""
                SELECT date FROM evening
                ORDER BY id DESC
                LIMIT 1
            """)
            cursor = cursor.fetchone()
            if cursor is not None and cursor[0] == bedtime[:10]:
                connection.execute("""
                    DELETE FROM evening
                    WHERE id = (SELECT MAX(id) FROM evening)
                """)
                connection.commit()
                clear_active_sleep()
                print('Last bedtime cleared.')
            else:
                print('No matching evening entry.')
        except sqlite3.Error as error:
            connection.rollback()
            print(error)
            return
        finally:
            connection.close()
    else:
        print('No bedtime registered.')
        return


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
                distractions: object = loaded.get(  # type: ignore
                    "distractions", 0
                )
                if start_at == '':
                    return None
                if (
                    isinstance(start_at, str)
                    and isinstance(is_paused, bool)
                    and isinstance(elapsed, int)
                    and (isinstance(active_since, str) or active_since is None)
                    and isinstance(distractions, int)
                ):
                    return {
                        "start_at": start_at,
                        "is_paused": is_paused,
                        "elapsed": elapsed,
                        "active_since": active_since,
                        "distractions": distractions
                    }
        except (json.JSONDecodeError, OSError):
            return None
    return None


def save_active_session(
    start_at: str,
    elapsed: int,
    is_paused: bool,
    active_since: str | None = None,
    distractions: int = 0
) -> None:
    folder: str = os.path.dirname(ACTIVE_SESSION_FILE)
    if folder:
        os.makedirs(folder, exist_ok=True)
    payload: dict[str, str | int | bool | None] = {
        "start_at": start_at,
        "elapsed": elapsed,
        "is_paused": is_paused,
        "active_since": active_since,
        "distractions": distractions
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
    distractions: object = active_session["distractions"]
    if not isinstance(distractions, int):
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
        distractions += 1
        save_active_session(
            start_at,
            elapsed_value,
            is_paused,
            active_since,
            distractions
            )
        print('Pause.')
        return
    if is_paused is True:
        active_since = now_dt.isoformat()
        is_paused = False
        save_active_session(
            start_at, elapsed_value, is_paused, active_since, distractions
        )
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
    distractions: object = active_session["distractions"]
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
    try:
        connection = create_tables()
    except sqlite3.Error as error:
        print(error)
        return
    try:
        connection.execute("""
            INSERT INTO focus_sessions (
            start_at,
            end_at,
            duration,
            distractions
            )
            VALUES (?, ?, ?, ?)
        """, (
            start_at.isoformat(),
            end_at.isoformat(),
            duration,
            distractions
            ))
        connection.commit()
    except (ValueError, sqlite3.Error) as error:
        connection.rollback()
        print(error)
        return
    finally:
        connection.close()
    hours: int = duration // 3600
    minutes: int = (duration % 3600) // 60
    seconds: int = duration % 60
    print(f'Focus time: {hours:02d}:{minutes:02d}:{seconds:02d}')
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
        print('No active sleep session')
        start_at: str | None = ask_datetime(
            'Start at (YYYY-MM-DDTHH:MM): ', allow_empty=False
        )
        if start_at is None:
            return
    end_at = datetime.datetime.now().isoformat(timespec="seconds")
    end_dt: datetime.datetime = datetime.datetime.fromisoformat(end_at)
    start_dt: datetime.datetime = datetime.datetime.fromisoformat(start_at)
    if end_dt <= start_dt:
        print('End time must be after start time!')
        return
    duration: int = int((end_dt - start_dt).total_seconds())
    duration_hours: int = duration // 3600
    duration_minutes: int = duration % 3600 // 60
    print(f'Sleep duration: {duration_hours}h {duration_minutes}m ')
    print(
        '\nHow easy was it to wake up?\n'
        '1 - Extremely difficult to wake up\n'
        '2 - Very sleepy after waking up\n'
        '3 - Woke up with a little effort\n'
        '4 - Woke up easily and feel alert\n'
        '5 - Fully alert immediately after waking up'
    )
    wake_state: int | str | None = ask_optional_int(
        'Wake state (1-5, Enter to skip): ', 1, 5
    )
    if wake_state is None:
        return
    if wake_state == '':
        wake_state = None
    try:
        connection = create_tables()
    except sqlite3.Error as error:
        print(error)
        return
    try:
        connection.execute("""
            INSERT INTO sleep_sessions (start_at, end_at, wake_state)
            VALUES (?, ?, ?)
        """, (start_dt.isoformat(timespec="seconds"), end_at, wake_state))
        connection.commit()
    except (ValueError, sqlite3.Error) as error:
        connection.rollback()
        print(error)
        return
    finally:
        connection.close()
    clear_active_sleep()
    print(f'{start_at} - saved')
    check_for_updates()


def calculate_focus_hours(bedtime: str) -> float | None:
    try:
        connection = create_tables()
    except sqlite3.Error as error:
        print(error)
        return
    try:
        cursor = connection.execute("""
            SELECT MAX(end_at) FROM sleep_sessions
            WHERE julianday(end_at) <= julianday(?)
        """, (bedtime,))
        last_wake: str | None = cursor.fetchone()[0]
        if not last_wake:
            print('No registered wake up time')
            return
        cursor = connection.execute("""
            SELECT SUM(duration) FROM focus_sessions
            WHERE julianday(start_at) >= julianday(?)
              AND julianday(end_at) <= julianday(?)
        """, (last_wake, bedtime))
        result_raw: int | None = cursor.fetchone()[0]
        if result_raw is None:
            print('No focus time after wake up')
            return 0.0
        result_parsed: float = result_raw / 3600
        return result_parsed
    except (ValueError, sqlite3.Error) as error:
        print(error)
    finally:
        connection.close()


def log_evening() -> None:
    if load_active_session() is not None:
        print('Stop your focus session first.')
        return
    if load_active_sleep():
        print('Bedtime already registered.')
        return
    date = datetime.date.today().isoformat()
    bedtime = datetime.datetime.now().isoformat(timespec="seconds")
    focus_hours: float | None = calculate_focus_hours(bedtime)
    if focus_hours is None:
        prompt = 'Total focus hours (Enter to skip): '
    else:
        prompt = 'Additional focus hours (Enter to skip): '
    additional_focus_hours = ask_optional_float(prompt, 0.0)
    if additional_focus_hours is None:
        return
    if isinstance(additional_focus_hours, float):
        focus_hours = (focus_hours or 0.0) + additional_focus_hours
    if focus_hours is not None:
        total_minutes = int(focus_hours * 60)
        hours = total_minutes // 60
        minutes = total_minutes % 60
        print(f'Focus duration: {hours:02d}:{minutes:02d}')
    print(
        '\nHow well could I work for another hour?\n'
        '1 - Continuing is almost impossible\n'
        '2 - Could work for another 10-15 minutes\n'
        '3 - Could work for about another 30 minutes\n'
        '4 - Could work for another hour with effort\n'
        '5 - Could work productively for another hour or longer'
    )
    evening_state: int | str | None = ask_optional_int(
        'Evening state (1-5, Enter to skip): ', 1, 5
    )
    if evening_state is None:
        return
    if evening_state == '':
        evening_state = None
    try:
        connection = create_tables()
    except sqlite3.Error as error:
        print(error)
        return
    try:
        connection.execute("""
            INSERT INTO evening (date, focus_hours, evening_state)
            VALUES (?, ?, ?)
        """, (date, focus_hours, evening_state))
        connection.commit()
    except (ValueError, sqlite3.Error) as error:
        connection.rollback()
        print(error)
        return
    finally:
        connection.close()
    save_active_sleep(bedtime)
    print(f'{date} - saved')


if __name__ == "__main__":
    if not run_migrations():
        print('Migration failed.')
        sys.exit(1)
    if len(sys.argv) < 2:
        print(
            'Usage: python main.py '
            '<start|stop|pause|sleep|evening|history|update|undo>'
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
    elif sys.argv[1] == "undo":
        undo()
    else:
        print(f"Unknown command: {sys.argv[1]}")
