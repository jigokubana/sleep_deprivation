import csv
import sqlite3
import os
import datetime


def run_migrations() -> bool:
    migrations = [
        ('data/sleep_sessions.csv',
         'import_sleep_csv', import_sleep_sessions),
        ('data/sessions.csv',
         'import_focus_csv', import_focus_sessions),
        ('data/evening.csv',
         'import_evening_csv', import_evening)
    ]
    connection = create_tables()
    try:
        for filename, name, importer in migrations:
            if not os.path.exists(filename):
                continue
            if is_migration_applied(connection, name):
                continue

            importer(filename)

            if not is_migration_applied(connection, name):
                return False
        return True
    finally:
        connection.close()


def migration_registration(
    connection: sqlite3.Connection,
    name: str
) -> None:
    now = datetime.datetime.now().isoformat(
        timespec='minutes'
        )
    connection.execute("""
        INSERT INTO migrations(name, applied_at)
        VALUES (?, ?)
    """, (name, now))


def is_migration_applied(
    connection: sqlite3.Connection,
    name: str
) -> bool:
    cursor = connection.execute("""
        SELECT 1 FROM migrations WHERE name = ?
    """, (name,))
    result = cursor.fetchone()
    if result:
        return True
    return False


def create_tables() -> sqlite3.Connection:
    os.makedirs("data", exist_ok=True)
    connection = sqlite3.connect("data/telemetry.db")
    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS sleep_sessions (
            start_at TEXT NOT NULL,
            end_at TEXT,
            wake_state INTEGER
            );
            """)
        connection.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS ux_sleep_deprivation_start_at
            ON sleep_sessions(start_at)
            """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS focus_sessions (
            start_at TEXT NOT NULL,
            end_at TEXT NOT NULL,
            duration INTEGER NOT NULL,
            distractions INTEGER
            );
            """)
        connection.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS ux_focus_sessions_start_at
            ON focus_sessions(start_at)
            """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS evening (
            id INTEGER PRIMARY KEY,
            date TEXT NOT NULL,
            focus_hours REAL,
            evening_state INTEGER
            );
            """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS migrations (
            name TEXT PRIMARY KEY NOT NULL,
            applied_at TEXT NOT NULL
            );
            """)
        connection.commit()
    except sqlite3.Error:
        connection.close()
        raise
    return connection


def import_evening(filename: str) -> None:
    with open(filename, "r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        headers = next(reader, None)
        if headers != ['date', 'focus_hours', 'evening_state']:
            print('Invalid CSV headers. Expected evening session data.')
            return
        try:
            connection = create_tables()
        except sqlite3.Error as error:
            print(error)
            return
        try:
            check: bool = is_migration_applied(
                connection,
                "import_evening_csv"
                )
            if check:
                return
            for row in reader:
                date, focus_hours, evening_state = row
                date = date if date else None
                focus_hours = float(focus_hours) if focus_hours else None
                evening_state = int(evening_state) if evening_state else None
                connection.execute("""
                    INSERT INTO evening(date, focus_hours, evening_state)
                    VALUES (?, ?, ?)
                """, (date, focus_hours, evening_state))
            migration_registration(connection, "import_evening_csv")
            connection.commit()
        except (ValueError, sqlite3.Error) as error:
            connection.rollback()
            print(error)
            return
        finally:
            connection.close()


def import_focus_sessions(filename: str) -> None:
    with open(filename, "r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        headers = next(reader, None)
        if headers != ['start_at', 'end_at', 'duration', 'distractions']:
            print('Invalid CSV headers. Expected focus session data.')
            return
        try:
            connection = create_tables()
        except sqlite3.Error as error:
            print(error)
            return
        try:
            check: bool = is_migration_applied(
                connection,
                "import_focus_csv"
                )
            if check:
                return
            for row in reader:
                start_at, end_at, duration, distractions = row
                start_at = start_at if start_at else None
                end_at = end_at if end_at else None
                duration = int(duration) if duration else None
                distractions = int(distractions) if distractions else None
                connection.execute("""
                    INSERT INTO focus_sessions(
                    start_at, end_at, duration, distractions
                    )
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(start_at) DO NOTHING
                """, (start_at, end_at, duration, distractions))
            migration_registration(connection, "import_focus_csv")
            connection.commit()
        except (ValueError, sqlite3.Error) as error:
            connection.rollback()
            print(error)
        finally:
            connection.close()


def import_sleep_sessions(filename: str) -> None:
    with open(filename, "r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        headers = next(reader, None)
        if headers != ['start_at', 'end_at', 'wake_state']:
            print('Invalid CSV headers. Expected sleep session data.')
            return
        try:
            connection = create_tables()
        except sqlite3.Error as error:
            print(error)
            return
        try:
            check: bool = is_migration_applied(
                connection,
                "import_sleep_csv"
                )
            if check:
                return
            for row in reader:
                start_at, end_at, wake_state = row
                start_at = start_at if start_at else None
                end_at = end_at if end_at else None
                wake_state = int(wake_state) if wake_state else None
                connection.execute("""
                INSERT INTO sleep_sessions (start_at , end_at, wake_state)
                VALUES (?, ?, ?)
                ON CONFLICT(start_at) DO NOTHING
                """, (start_at, end_at, wake_state))
            migration_registration(connection, "import_sleep_csv")
            connection.commit()
        except (ValueError, sqlite3.Error) as error:
            connection.rollback()
            print(error)
        finally:
            connection.close()


if __name__ == "__main__":
    run_migrations()
