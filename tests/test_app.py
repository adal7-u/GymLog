import pytest
from datetime import date
import re
from database import (
    get_workouts_from_db,
    get_workout_by_id,
    save_workout_to_db,
    get_total_workouts
)


def test_home(client):
    response = client.get("/")
    assert response.status_code == 302
    assert response.headers['Location'] == '/dashboard'


def test_add_workout_page(client):
    response = client.get("/add")

    assert response.status_code == 200


def test_submit_workout(client, db_path):
    response = client.post("/add", data={
        "exercise": "Bench Press",
        "category": "Chest",
        "weight": "80",
        "sets": "3",
        "reps": "10"
    })

    assert response.status_code == 302

    workouts = get_workouts_from_db(db_path)

    assert len(workouts) == 1

    workout = workouts[0]

    assert workout["exercise"] == "Bench Press"
    assert workout["category"] == "Chest"
    assert workout["weight"] == 80
    assert workout["sets"] == 3
    assert workout["reps"] == 10
    assert workout["date"] == date.today().isoformat()


def test_edit_workout(client, db_path, sample_workout):
    response = client.post("/edit/1", data={
        "weight": "100",
        "sets": "4",
        "reps": "8"
    })

    assert response.status_code == 302

    workout = get_workout_by_id(1, db_path)

    assert workout is not None
    assert workout["weight"] == 100
    assert workout["sets"] == 4
    assert workout["reps"] == 8
    assert workout["exercise"] == "Bench Press"


def test_delete_workout(client, db_path, sample_workout):
    save_workout_to_db({
        "exercise": "Squat",
        "category": "Legs",
        "weight": 100,
        "sets": 4,
        "reps": 8,
        "date": "2026-11-21"
    }, db_path)

    response = client.post("/delete/1")

    assert response.status_code == 302

    workouts = get_workouts_from_db(db_path)

    assert len(workouts) == 1
    assert workouts[0]["id"] == 2
    assert workouts[0]["exercise"] == "Squat"


@pytest.mark.parametrize("field, value", [
    ("weight", "-80"),
    ("weight", "0"),
    ("weight", "1001"),
    ("weight", "nan"),
    ("weight", "inf"),
    ("weight", "abc"),
    ("sets", "0"),
    ("sets", "101"),
    ("reps", "0"),
    ("reps", "1001"),
    ("exercise", "   "),
    ("category", "")
])
def test_invalid_workout(client, db_path, field, value):
    data = {
        "exercise": "Bench Press",
        "category": "Chest",
        "weight": "80",
        "sets": "3",
        "reps": "10"
    }

    data[field] = value
    client.get('/add')
    response = client.post("/add", data=data)

    assert response.status_code == 400
    assert get_total_workouts(db_path) == 0


@pytest.mark.parametrize("field", [
    "exercise", "category", "weight", "sets", "reps"
])
def test_missing_field(client, db_path, field):
    data = {
        "exercise": "Bench Press",
        "category": "Chest",
        "weight": "80",
        "sets": "3",
        "reps": "10"
    }

    data.pop(field)

    response = client.post("/add", data=data)

    assert response.status_code == 400
    assert get_total_workouts(db_path) == 0


@pytest.mark.parametrize("field, value", [
    ("weight", "0"),
    ("weight", "nan"),
    ("weight", "inf"),
    ("weight", "1001"),
    ("sets", "101"),
    ("reps", "1001"),
    ("weight", "abc")
])
def test_invalid_edit(client, db_path, sample_workout,
                      field, value):
    data = {
        "weight": "100",
        "sets": "4",
        "reps": "8"
    }

    data[field] = value

    response = client.post("/edit/1", data=data)

    assert response.status_code == 400

    workout = get_workout_by_id(1, db_path)

    assert workout["weight"] == 80
    assert workout["sets"] == 3
    assert workout["reps"] == 10


def test_workout_list(client, sample_workout):
    response = client.get("/workouts")

    assert response.status_code == 200
    assert "Bench Press" in response.get_data(as_text=True)


def test_edit_page(client, sample_workout):
    response = client.get("/edit/1")

    assert response.status_code == 200


def test_nonexistent_workout(client):
    response = client.get("/edit/999")

    assert response.status_code == 404


def test_dashboard(client, sample_workout):
    response = client.get("/dashboard")

    assert response.status_code == 200


def test_delete_requires_post(client, db_path, sample_workout):
    response = client.get("/delete/1")

    assert response.status_code == 405
    assert get_total_workouts(db_path) == 1


def test_dashboard_personal_records(client, db_path, sample_workout):
    save_workout_to_db(
        {**sample_workout, "weight": 125},
        db_path
    )

    response = client.get('/dashboard')

    assert response.status_code == 200
    assert b"Bench Press" in response.data
    assert b"125.0 kg" in response.data

def test_dashboard_empty_personal_records(client):
    response = client.get('/dashboard')

    assert response.status_code == 200
    assert b"No personal records yet" in response.data

def test_progress_default_exercise(client, sample_workout):
    response = client.get('/progress')

    assert response.status_code == 200
    assert b'Bench Press' in response.data
    assert b'80.0' in response.data

def test_progress_selected_exercise(client, db_path, sample_workout):
    save_workout_to_db({
        **sample_workout,
        "exercise": "Deadlift",
        "weight": 180
    }, db_path)

    response = client.get('/progress?exercise=deadlift')

    assert response.status_code == 200
    assert b'<td>180.0</td>' in response.data
    assert b'<td>80.0</td>' not in response.data

def test_progress_empty_database(client):
    response = client.get('/progress')

    assert response.status_code == 200
    assert b'No exercises recorded yet' in response.data

def test_progress_nonexistent_exercise(client, sample_workout):
    response = client.get('/progress?exercise=squat')

    assert response.status_code == 200
    assert b'No progress data found' in response.data

def test_missing_csrf_token(client, monkeypatch, db_path):
    monkeypatch.setitem(client.application.config,
                        "WTF_CSRF_ENABLED", True)

    response = client.post('/add', data={
        'exercise': 'Bench Press',
        'category': 'Chest',
        'weight': 80,
        'sets': 3,
        'reps': 10
    })

    assert response.status_code == 400
    assert b'CSRF token is missing' in response.data
    assert get_total_workouts(db_path) == 0

def test_invalid_csrf_token(client, monkeypatch, db_path):
    monkeypatch.setitem(client.application.config,
                        "WTF_CSRF_ENABLED", True)

    client.get('/add')

    response = client.post('/add', data={
        'exercise': 'Bench Press',
        'category': 'Chest',
        'weight': 80,
        'sets': 3,
        'reps': 10,
        'csrf_token': 'fake_token'
    })

    assert response.status_code == 400
    assert b'CSRF token is invalid' in response.data
    assert get_total_workouts(db_path) == 0

def test_valid_csrf_token(client, monkeypatch, db_path):
    monkeypatch.setitem(client.application.config,
                        "WTF_CSRF_ENABLED", True)

    page = client.get('/add')

    match = re.search(
        r'name="csrf_token" value="([^"]+)"',
        page.get_data(as_text=True)
    )

    assert match is not None
    token = match.group(1)

    response = client.post('/add', data={
        'exercise': 'Bench Press',
        'category': 'Chest',
        'weight': 80,
        'sets': 3,
        'reps': 10,
        'csrf_token': token
    })

    assert response.status_code == 302
    assert get_total_workouts(db_path) == 1

def test_delete_without_csrf(client, monkeypatch, db_path, sample_workout):
    monkeypatch.setitem(client.application.config,
                        "WTF_CSRF_ENABLED", True)

    workout = get_workouts_from_db(db_path)[0]
    workout_id = workout['id']

    response = client.post(f'/delete/{workout_id}')

    assert response.status_code == 400
    assert b'CSRF token is missing' in response.data
    assert get_total_workouts(db_path) == 1
    assert get_workout_by_id(workout_id, db_path) is not None