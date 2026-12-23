import math 

def validate_workout(weight, sets, reps):
    if not math.isfinite(weight) or  not 0 < weight <= 1000:
        return 'Invalid workout weight'
    if not 1 <= sets <= 100:
        return 'Invalid number of sets'
    if not 1 <= reps <= 1000:
        return 'Invalid number of reps'

    return None
    