import sqlite3


def history() -> None:
    connect = sqlite3.connect("data/telemetry.db")
    cursor = connect.execute("""
    SELECT * FROM sleep_sessions
    ORDER BY start_at DESC
    LIMIT 5
    """)
    for row in cursor:
        print(row)
    connect.close()


if __name__ == "__main__":
    history()
