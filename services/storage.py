import sqlite3
from pathlib import Path
import pandas as pd

DB_PATH = Path("database/goals.db")

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_database():
    create_table()
    create_goals_table()

def create_table():
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS daily_goals (
            date TEXT PRIMARY KEY,
            wake_up_time TEXT,
            gym INTEGER,
            reading_minutes INTEGER
            )
            """
        )

        conn.commit()

def save_daily_goal(date, wake_up_time, gym, reading_minutes):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT OR REPLACE INTO daily_goals
            (date, wake_up_time, gym, reading_minutes)
            VALUES (?, ?, ?, ?)
            """, (date, wake_up_time, gym, reading_minutes)
                       )
        conn.commit()


def get_all_goals():
    with get_connection() as conn:
        return pd.read_sql("SELECT * FROM daily_goals ORDER BY date", conn)
    

def reset_database():
    with get_connection() as conn:
        conn.execute("DROP TABLE IF EXISTS daily_goals")
        conn.commit()
    create_table()


def create_goals_table():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            metric TEXT NOT NULL,
            operator TEXT NOT NULL,
            target_value TEXT NOT NULL,
            weight INTEGER DEFAULT 1,
            activate INTEGER DEFAULT 1
            )
            """
        )
        conn.commit()


def save_goal(metric, operator, target_value, weight=1, activate=1):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO goals (metric, operator, target_value, weight, activate)
            VALUES (?, ?, ?, ?, ?)
            """,
            (metric, operator, str(target_value), weight, activate)
        )
        conn.commit()


def get_activate_goals():
    with get_connection() as conn:
        return pd.read_sql(
            "SELECT * FROM goals WHERE activate = 1 ORDER BY id",
            conn
        )
    

def deactivate_goals(goal_id):
    with get_connection() as conn:
        conn.execute(
            "UPDATE goals SET activate = 0 WHERE id = ?",
            (goal_id,)
        )
        conn.commit()

def get_all_goals_config():
    with get_connection() as conn:
        return pd.read_sql(
            "SELECT * FROM goals ORDER BY id",
            conn
        )
    

def update_goal(goal_id, target_value, weight, activate):
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE goals
            SET target_value = ?, weight = ?, activate = ?
            WHERE id = ?
            """,
            (target_value, weight, int(activate), goal_id)
        )
        conn.commit()


def delete_goal(goal_id: int):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM goals WHERE id = ?",
            (goal_id,)
        )
        conn.commit()