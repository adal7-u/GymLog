import pytest
from app import app
from database import create_database, save_workout_to_db


@pytest.fixture
def db_path(tmp_path):
    path = tmp_path / "test_gym.db"
    create_database(path)
    return path


@pytest.fixture
def client(db_path, monkeypatch):
    monkeypatch.setitem(app.config, "DATABASE", db_path)
    monkeypatch.setitem(app.config, "TESTING", True)
    monkeypatch.setitem(app.config, "WTF_CSRF_ENABLED", False)

    with app.test_client() as client:
        yield client


@pytest.fixture
def sample_workout(db_path):
    workout = {
        "exercise": "Bench Press",
        "category": "Chest",
        "weight": 80,
        "sets": 3,
        "reps": 10,
        "date": "2026-11-21"
    }

    save_workout_to_db(workout, db_path)
    return workout