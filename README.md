# Student Register

A beginner Flask and SQLite app for managing student records.

## Features

- Add, edit and delete students
- User registration and login with hashed passwords
- File upload (PNG, JPG, PDF, DOC, DOCX)

## Setup

```bash
git clone <your-repo-url>
cd <your-repo-folder>
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. The database `users.db` is created on first run.

Set a `SECRET_KEY` environment variable for anything beyond local practice.

## Project structure

```
app.py             routes and database
templates/         HTML pages
static/style.css   design
requirements.txt   dependencies
```

## Known limitations

This is a learning project and is not ready to be hosted publicly:

- Student pages, the home page lists and uploads do not require login
- Delete uses a plain link and forms have no CSRF protection
- Debug mode is on in `app.py`
