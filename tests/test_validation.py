import pytest
from validation import validate_workout


@pytest.mark.parametrize("weight", [
    -10,
    0,
    1001,
    float("nan"),
    float("inf"),
    float("-inf")
])
def test_invalid_weight(weight):
    assert validate_workout(weight, 3, 10) == "Invalid workout weight"


@pytest.mark.parametrize("sets", [0, -1, 101])
def test_invalid_sets(sets):
    assert validate_workout(80, sets, 10) == "Invalid number of sets"


@pytest.mark.parametrize("reps", [0, -1, 1001])
def test_invalid_reps(reps):
    assert validate_workout(80, 3, reps) == "Invalid number of reps"


@pytest.mark.parametrize("weight, sets, reps", [
    (80, 3, 10),
    (0.5, 1, 1),
    (1000, 100, 1000)
])
def test_valid_workout(weight, sets, reps):
    assert validate_workout(weight, sets, reps) is None