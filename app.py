from flask import Flask, render_template, request, redirect, url_for
from database import get_workouts_from_db, save_workout_to_db, get_workout_by_id, update_workout_in_db, delete_workout_from_db, get_total_workouts, get_total_volume
from datetime import date
from validation import validate_workout 
from database import DEFAULT_DB_PATH, create_database, get_personal_records, get_exercise_progress
from flask_wtf.csrf import CSRFProtect, CSRFError
import secrets


app = Flask(__name__)
app.config['DATABASE'] = DEFAULT_DB_PATH
app.config['SECRET_KEY'] = secrets.token_hex(32)
csrf = CSRFProtect(app)

create_database(app.config['DATABASE'])

@app.errorhandler(CSRFError)
def handle_csrf_error(error):
    return render_template(
        'error.html',
        message=error.description
    ), 400

@app.route('/')
def home():
    return redirect(url_for('dashboard'))

@app.route('/workouts')
def view_workouts():
    workouts = get_workouts_from_db(app.config['DATABASE'])
    return render_template('workout.html', workouts=workouts)

@app.route('/add', methods=['GET', 'POST'])
def add_workout():
    if request.method == 'POST':
        exercise = request.form.get('exercise', '').strip()
        category = request.form.get('category', '').strip()
        
        try:
            weight = float(request.form['weight'])
            sets = int(request.form['sets'])
            reps = int(request.form['reps'])
        except (ValueError, KeyError):
            return render_template(
                'error.html', message='Invalid numerical values'
            ), 400 
        

        if not exercise or not category:
            return render_template(
                'error.html', message='Exercise and category are required'
            ), 400
            

        error = validate_workout(weight, sets, reps)

        if error:
            return render_template('error.html', message=error), 400

        new_workout = {
            'exercise': exercise,
            'category': category,
            'weight': weight,
            'sets': sets,
            'reps': reps,
            'date': date.today().isoformat()
            
    
        }

        save_workout_to_db(new_workout, app.config['DATABASE'])

        return redirect(url_for('view_workouts'))

    return render_template('add_workout.html')


@app.route('/edit/<int:workout_id>', methods=['GET', 'POST'])
def edit_workout(workout_id):
    
    workout = get_workout_by_id(workout_id, app.config['DATABASE'])

    if workout is None:
        return render_template(
            'error.html', message='Workout not found'
        ), 404

    if request.method == 'POST':

        try:
            weight= float(request.form['weight'])
            sets = int(request.form['sets'])
            reps = int(request.form['reps'])
    
        except (ValueError, KeyError):
            return render_template(
                'error.html', message='Please enter a valid number'
            ), 400

        error = validate_workout(weight, sets, reps)

        if error:
            return render_template('error.html', message=error), 400
            

        

        update_workout_in_db(
            workout_id, weight, sets, reps, app.config['DATABASE']
        )

        return redirect(url_for('view_workouts'))

    return render_template('edit_workout.html', workout=workout)

@app.route('/delete/<int:workout_id>', methods=['POST'])
def delete_workout(workout_id):
    delete_workout_from_db(workout_id, app.config['DATABASE'])
    return redirect(url_for('view_workouts'))

@app.route('/dashboard')
def dashboard():
    total_workouts = get_total_workouts(app.config['DATABASE'])
    total_volume = get_total_volume(app.config['DATABASE'])
    personal_records = get_personal_records(app.config['DATABASE'])
    
    return render_template('dashboard.html', total_workouts=total_workouts, total_volume=total_volume, personal_records=personal_records)

@app.route('/progress')
def progress():
    db_path = app.config['DATABASE']

    records = get_personal_records(db_path)
    exercises = [record['exercise'] for record in records]

    selected_exercise = request.args.get('exercise', '')


    if not selected_exercise and exercises:
        selected_exercise = exercises[0]

    progress_data = get_exercise_progress(selected_exercise, db_path)

    return render_template(
        'progress.html',
        exercises=exercises,
        selected_exercise=selected_exercise,
        progress_data=[dict(row) for row in progress_data]
        
    )


if __name__ == '__main__':
    app.run(port=5001)







