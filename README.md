
# GymLog

[![GymLog Tests](https://github.com/adal7-u/GymLog/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/adal7-u/GymLog/actions/workflows/tests.yml)

GymLog is a Python-based workout tracking application that allows users to record workouts, monitor training volume, track personal records and visualise strength progression over time.

The project originally started as a command-line application using JSON storage before evolving into a Flask web application backed by a SQLite database.

## Features

- Add, view, update and delete workouts
- Dashboard displaying workout statistics
- Automatic training volume calculation
- Personal records for individual exercises
- Interactive exercise progress charts
- Persistent SQLite database storage
- Responsive dark-themed interface
- Server-side input validation
- CSRF protection
- Reusable error pages
- Command-line interface

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Flask | Web framework |
| SQLite | Database management |
| HTML and Jinja2 | Template rendering |
| CSS | Responsive interface |
| JavaScript and Chart.js | Data visualisation |
| Flask-WTF | CSRF protection |
| pytest | Automated testing |

## Installation

Python 3.14 is recommended.

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the web application:

```bash
python app.py
```

Open http://127.0.0.1:5001 in your browser.

The SQLite database is automatically created on startup.

## Command-Line Interface

To use GymLog without the web interface:

```bash
python main.py
```

## Testing

GymLog currently includes 78 automated tests covering database operations, application routes, input validation and CSRF protection.

Run the test suite:

```bash
python -m pytest tests/ -v
```

## Project Structure

```text
GymLog/
├── app.py
├── main.py
├── database.py
├── validation.py
├── requirements.txt
├── static/
│   ├── style.css
│   └── progress.js
├── templates/
├── tests/
├── .gitignore
└── README.md
```

## Engineering Practices

- Separation of application, database and validation logic
- Parameterised SQL queries
- Automatic database connection management
- Shared input validation
- Isolated test databases
- Reusable HTML templates
- Dependency version pinning

## Current Limitations

GymLog is designed as a local, single-user application. It does not currently support user authentication or multiple user accounts.

Progress charts require an internet connection to load Chart.js. Personal records represent the highest recorded weight rather than an estimated one-repetition maximum.

## Future Improvements

- User authentication
- Workout date selection
- Advanced training analytics
- Workout routines and goal tracking
- Production deployment

## Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Workout History
![Workout History](screenshots/workouts.png)

### Exercise Progress
![Exercise Progress](screenshots/progress.png)

