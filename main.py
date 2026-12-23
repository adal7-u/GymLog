from datetime import date 
import math
from validation import validate_workout
from database import (
    create_database,
    save_workout_to_db,
    get_workouts_from_db,
    update_workout_in_db,
    delete_workout_from_db
)


def get_positive_number(prompt, number_type):
    while True:
        try:
            number = number_type(input(prompt))

            if number > 0 and (isinstance(number, int) or math.isfinite(number)):
                return number 
            else:
                print('Number must be greater than 0')
        except ValueError:
            print('Enter a valid number') 

def add_workout(workouts):
    while True:
        exercise = input('Enter your exercise:').strip()

        if exercise:
            break
        else:
            print('Exercise cannot be empty')

    while True:
        category = input('Enter muscle group:').strip().title()

        if category:
            break
        else:
            print('Category cannot be empty')


    weight = get_positive_number('Enter weight in kg:', float)
    sets = get_positive_number('Enter number of sets:', int)
    reps = get_positive_number('Enter number of reps:', int)

    error = validate_workout(weight, sets, reps)

    if error:
        print(error)
        return

    workout_date = date.today().isoformat()

    workout = {
        'exercise': exercise,
        'category': category,
        'weight': weight,
        'sets': sets,
        'reps': reps,
        'date': workout_date
    }

    save_workout_to_db(workout)
    workouts[:] = get_workouts_from_db()
    print('Workout added successfully ')



def view_workouts(workouts):

    if len(workouts) == 0:
        print('There are no workouts to display')
        return 

    for index, workout in enumerate(workouts):
        print(f"\nworkout {index + 1}")
        print(f"Exercise: {workout['exercise']}")
        print(f"Category: {workout['category']}")
        print(f"Weight: {workout['weight']}")
        print(f"Sets: {workout['sets']}")
        print(f"Reps: {workout['reps']}")
        print(f"Date: {workout['date']}")

def view_exercise_progress(workouts):
    
    exercise_name = input('Enter the exercise:').strip().lower()

    found = False

    for workout in workouts:
        if workout['exercise'].lower() == exercise_name:

            found = True

            print(f"date: {workout['date']}")
            print(f"weight: {workout['weight']} kg")
            print(f"sets: {workout['sets']}")
            print(f"reps: {workout['reps']} ")
            print('------------------------')

    if not found:
        print('No workouts found for that exercise')


def calculate_total_volume(workouts):
    total_volume = 0 

    for workout in workouts:
        total_volume += workout['weight'] * workout['sets'] * workout['reps']
        
    return total_volume

def delete_workout(workouts):

    if len(workouts) == 0:
     print('There are no workouts to delete:')
     return workouts
    
    for index, workout in enumerate(workouts):
        print(index + 1, workout['exercise'])
    try:
        choice = int(input('Enter which workout number to delete'))

        if 1 <= choice <= len(workouts):
            index = choice - 1
            workout_id = workouts[index]['id']
            
            delete_workout_from_db(workout_id)
            workouts[:] = get_workouts_from_db()
            
            print('Workout deleted successfully')

            
        else:
            print('Invalid workout number')
    except ValueError:
        print('Enter a valid number')

def update_workout(workouts):

    if len(workouts) == 0:
        print('There are no workouts to update')
        return 
    
    for index, workout in enumerate(workouts):
        print(index + 1, workout['exercise'])
        
    try:
        choice = int(input('Enter which workout number you want to update'))
            
        if 1 <= choice <= len(workouts):
                index = choice - 1
                selected_workout = workouts[index]

                workout_id = selected_workout['id']
                new_weight = get_positive_number('Enter new weight in kg:', float)
                new_sets = get_positive_number('Enter new sets:', int)
                new_reps = get_positive_number('Enter new reps:', int)

                error = validate_workout(new_weight, new_sets, new_reps)

                if error:
                    print(error)
                    return
                update_workout_in_db(workout_id, new_weight, new_sets, new_reps)
                workouts[:] = get_workouts_from_db()
                print(f"{selected_workout['exercise']} updated successfully!")
        else:
            print('Invalid workout number')

    except ValueError:
        print('Enter a valid wokrout number')


def main():
    create_database()
    workouts = get_workouts_from_db()

    while True:
    
        print('----- GYM LOG -----')
        print('1. Add workout')
        print('2. View workouts')
        print('3. Calculate Total Volume')
        print('4. Delete workout')
        print('5. Exit')    
        print('6. Update Workout') 
        print('7. View exercise progress')


        choice = (input('Enter your choice:'))

        if choice == '1':
            add_workout(workouts)
        

        elif choice == '2':
            view_workouts(workouts)

        elif choice == '3':
            total_volume = calculate_total_volume(workouts)
            print(f'Total_volume: {total_volume:.2f} kg')
        

        elif choice == '4':
            delete_workout(workouts)

        elif choice == '5':
            print('Goodbye')
            break

        elif choice == '6':
            update_workout(workouts)


        elif choice == '7':
            view_exercise_progress(workouts)

        else:
            print('Invalid choice, please enter a number between 1 and 7')


if __name__ == '__main__':
    main()