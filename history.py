import sqlite3
from init_db import create_tables


def history() -> None:
    connection = None
    try:
        connection = create_tables()
        cursor = connection.execute("""
        SELECT * FROM sleep_sessions
        ORDER BY start_at DESC
        LIMIT 5
        """)
        for row in cursor:
            print(row)
    except sqlite3.Error as error:
        print(error)
        return None
    finally:
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    history()
