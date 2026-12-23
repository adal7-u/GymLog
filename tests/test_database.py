import sqlite3
import pytest

from database import (
    create_database,
    get_connection,
    get_total_workouts,
    get_total_volume,
    save_workout_to_db,
    update_workout_in_db,
    delete_workout_from_db,
    get_workouts_from_db,
    get_workout_by_id,
    get_personal_records,
    get_exercise_progress
)


def test_empty_workouts(db_path):
    assert get_total_workouts(db_path) == 0


def test_three_workouts(db_path, sample_workout):
    save_workout_to_db(sample_workout, db_path)
    save_workout_to_db(sample_workout, db_path)

    assert get_total_workouts(db_path) == 3


def test_total_volume(db_path, sample_workout):
    save_workout_to_db({
        **sample_workout,
        "weight": 100,
        "sets": 4,
        "reps": 8
    }, db_path)

    save_workout_to_db({
        **sample_workout,
        "weight": 120,
        "sets": 3,
        "reps": 5
    }, db_path)

    assert get_total_volume(db_path) == 7400


def test_empty_volume(db_path):
    assert get_total_volume(db_path) == 0


def test_save_workout(db_path):
    workout = {
        "exercise": "Bench Press",
        "category": "Chest",
        "weight": 80,
        "sets": 3,
        "reps": 10,
        "date": "2026-11-18"
    }

    save_workout_to_db(workout, db_path)

    with get_connection(db_path) as connection:
        saved = connection.execute(
            "SELECT * FROM workouts"
        ).fetchone()

    assert saved is not None
    assert saved["id"] == 1

    for field, value in workout.items():
        assert saved[field] == value


def test_update_workout(db_path, sample_workout):
    update_workout_in_db(1, 100, 4, 8, db_path)

    updated = get_workout_by_id(1, db_path)

    assert updated is not None
    assert updated["weight"] == 100
    assert updated["sets"] == 4
    assert updated["reps"] == 8
    assert updated["exercise"] == sample_workout["exercise"]


def test_delete_workout(db_path, sample_workout):
    save_workout_to_db({
        **sample_workout,
        "exercise": "Squat",
        "category": "Legs"
    }, db_path)

    delete_workout_from_db(1, db_path)

    remaining = get_workouts_from_db(db_path)

    assert len(remaining) == 1
    assert remaining[0]["id"] == 2
    assert remaining[0]["exercise"] == "Squat"


def test_get_workout_by_id(db_path, sample_workout):
    workout = get_workout_by_id(1, db_path)

    assert workout is not None
    assert workout["exercise"] == "Bench Press"
    assert workout["weight"] == 80


def test_nonexistent_workout(db_path):
    assert get_workout_by_id(999, db_path) is None


def test_empty_workout_list(db_path):
    assert get_workouts_from_db(db_path) == []


def test_workout_ordering(db_path, sample_workout):
    save_workout_to_db({
        **sample_workout,
        "date": "2026-11-23"
    }, db_path)

    save_workout_to_db({
        **sample_workout,
        "date": "2026-11-20"
    }, db_path)

    save_workout_to_db({
        **sample_workout,
        "date": "2026-11-23"
    }, db_path)

    workouts = get_workouts_from_db(db_path)

    assert [workout["id"] for workout in workouts] == [4, 2, 1, 3]


def test_database_initialisation(db_path, sample_workout):
    create_database(db_path)

    assert get_total_workouts(db_path) == 1


def test_required_fields(db_path, sample_workout):
    invalid_workout = {
        **sample_workout,
        "exercise": None
    }

    with pytest.raises(sqlite3.IntegrityError):
        save_workout_to_db(invalid_workout, db_path)

    assert get_total_workouts(db_path) == 1


def test_transaction_rollback(db_path):
    with pytest.raises(RuntimeError):
        with get_connection(db_path) as connection:
            connection.execute("""
                INSERT INTO workouts
                (exercise, category, weight, sets, reps, date)
                VALUES (?, ?, ?, ?, ?, ?)
            """, ("Squat", "Legs", 100, 3, 8, "2026-11-21"))

            raise RuntimeError("Simulated database failure")

    assert get_total_workouts(db_path) == 0

def test_personal_records(db_path, sample_workout):
    save_workout_to_db({
        **sample_workout,
        "exercise": "bench press",
        "weight": 125
    }, db_path)

    save_workout_to_db({
        **sample_workout,
        "exercise": "Squat",
        "weight": 160
    }, db_path)

    records = get_personal_records(db_path)

    assert len(records) == 2
    assert records[0]["exercise"] == "bench press"
    assert records[0]["max_weight"] == 125
    assert records[1]["exercise"] == "squat"
    assert records[1]["max_weight"] == 160


def test_empty_personal_records(db_path):
    assert get_personal_records(db_path) == []

def test_exercise_progress(db_path, sample_workout):
    save_workout_to_db(
        {**sample_workout, "weight": 100},
        db_path
    )

    save_workout_to_db(
        {**sample_workout, "weight": 120, "date": "2026-12-01"},
        db_path
    )

    save_workout_to_db(
        {**sample_workout, "exercise": "Deadlift", "weight": 180},
        db_path
    )

    progress = get_exercise_progress("bench press", db_path)

    assert len(progress) == 2
    assert progress[0]["date"] == "2026-11-21"
    assert progress[0]["max_weight"] == 100
    assert progress[1]["date"] == "2026-12-01"
    assert progress[1]["max_weight"] == 120

def test_empty_exercise_progress(db_path):
    progress = get_exercise_progress("Bench Press", db_path)

    assert progress == []

def test_nonexistent_exercise_progress(db_path, sample_workout):
    progress = get_exercise_progress("Squat", db_path)

    assert progress == []