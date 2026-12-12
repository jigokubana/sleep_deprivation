import csv
import sqlite3


def creation(filename: str) -> None:
    with open(filename, "r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        headers = next(reader, None)
        if headers != ['start_at', 'end_at', 'wake_state']:
            print('Invalid CSV headers. Expected sleep session data.')
            return
        connection = sqlite3.connect("data/telemetry.db")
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
    connection.commit()
    connection.close()


if __name__ == "__main__":
    filename: str = input()
    creation(filename)
