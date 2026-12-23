
import sqlite3
from pathlib import Path
from contextlib import contextmanager


DEFAULT_DB_PATH = Path(__file__).resolve().parent / "gym_log.db"


@contextmanager
def get_connection(db_path=DEFAULT_DB_PATH):
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def create_database(db_path=DEFAULT_DB_PATH):
    with get_connection(db_path) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS workouts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                exercise TEXT NOT NULL,
                category TEXT NOT NULL,
                weight REAL NOT NULL,
                sets INTEGER NOT NULL,
                reps INTEGER NOT NULL,
                date TEXT NOT NULL
            )
        """)


def save_workout_to_db(workout, db_path=DEFAULT_DB_PATH):
    with get_connection(db_path) as connection:
        connection.execute(
            """
            INSERT INTO workouts
                (exercise, category, weight, sets, reps, date)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                workout["exercise"],
                workout["category"],
                workout["weight"],
                workout["sets"],
                workout["reps"],
                workout["date"]
            )
        )


def get_workouts_from_db(db_path=DEFAULT_DB_PATH):
    with get_connection(db_path) as connection:
        return connection.execute(
            "SELECT * FROM workouts ORDER BY date DESC, id DESC"
        ).fetchall()


def update_workout_in_db(
    workout_id, new_weight, new_sets, new_reps,
    db_path=DEFAULT_DB_PATH
):
    with get_connection(db_path) as connection:
        connection.execute(
            """
            UPDATE workouts
            SET weight = ?, sets = ?, reps = ?
            WHERE id = ?
            """,
            (new_weight, new_sets, new_reps, workout_id)
        )


def delete_workout_from_db(workout_id, db_path=DEFAULT_DB_PATH):
    with get_connection(db_path) as connection:
        connection.execute(
            "DELETE FROM workouts WHERE id = ?",
            (workout_id,)
        )


def get_workout_by_id(workout_id, db_path=DEFAULT_DB_PATH):
    with get_connection(db_path) as connection:
        return connection.execute(
            "SELECT * FROM workouts WHERE id = ?",
            (workout_id,)
        ).fetchone()


def get_total_workouts(db_path=DEFAULT_DB_PATH):
    with get_connection(db_path) as connection:
        return connection.execute(
            "SELECT COUNT(*) FROM workouts"
        ).fetchone()[0]


def get_total_volume(db_path=DEFAULT_DB_PATH):
    with get_connection(db_path) as connection:
        return connection.execute(
            "SELECT COALESCE(SUM(weight * sets * reps), 0) FROM workouts"
        ).fetchone()[0]


def get_personal_records(db_path=DEFAULT_DB_PATH):
    with get_connection(db_path) as connection:
        return connection.execute("""
            SELECT
                LOWER(TRIM(exercise)) AS exercise,
                MAX(weight) AS max_weight
            FROM workouts
            GROUP BY LOWER(TRIM(exercise))
            ORDER BY exercise ASC
        """).fetchall()

def get_exercise_progress(exercise, db_path=DEFAULT_DB_PATH):
    with get_connection(db_path) as connection:
        return connection.execute("""
            SELECT date, MAX(weight) AS max_weight
            FROM workouts
            WHERE LOWER(TRIM(exercise)) = LOWER(TRIM(?))
            GROUP BY date
            ORDER BY date ASC
        """, (exercise,)).fetchall()

if __name__ == "__main__":
    create_database()
    print("Database initialised successfully.")