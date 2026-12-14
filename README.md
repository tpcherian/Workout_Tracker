# Workout Tracker

A local workout journal with a browser interface, a Python API, and SQLite storage. Group exercises into named sessions, record reps and weight, and review or edit previous workouts.

**Status: functional local prototype.** The main API workflows have been checked with a fresh temporary database. Input validation, packaging, and deployment still need work; see the [project status review](docs/PROJECT_STATUS.md).

## Features

- Create named workout sessions and continue the most recent session for up to one hour.
- Log an exercise with reps/distance and weight/time values.
- Browse workout history and session exercise counts.
- Update exercise values, exercise names, and session names.
- Delete individual exercises or whole sessions, and remove empty sessions.
- Use a browser interface with light and dark themes, or a terminal menu.

## Technology

| Component | Implementation |
| --- | --- |
| API | Python, FastAPI, Pydantic |
| Storage | SQLite through Python's `sqlite3` module |
| Browser interface | HTML, CSS, and vanilla JavaScript |
| Terminal interface | Python command-line menu |

The runnable web application uses `api.py` and `index.html`. The existing `package.json` references a Next.js project, but its application files are absent from this repository; the setup below uses the Python application.

## Run locally

Use Python **3.11 or newer**. The API was checked with Python 3.13.7 and the direct dependencies pinned in `requirements.txt`.

```bash
git clone https://github.com/tpcherian/Workout_Tracker.git
cd Workout_Tracker
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python database.py
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

On Windows, activate the environment with `.venv\Scripts\activate` instead of `source .venv/bin/activate`.

Keep that terminal running. In a second terminal, from the repository directory, start the browser interface:

```bash
python3 -m http.server 8080 --bind 127.0.0.1
```

Open **http://localhost:8080**. The page is configured to reach the API at **http://localhost:8000**. Interactive API documentation is available at **http://localhost:8000/docs**.

### First workout

1. Choose **Create New Session** and enter a name.
2. Enter an exercise, reps/distance, and weight/time, then select **Log Exercise**.
3. Use **Workout History**, **Edit Entries**, and **Manage Sessions** to review or change the stored data.

Create a session before logging your first exercise. The current form requires nonzero numeric values, so bodyweight exercises entered with zero weight need a validation improvement.

### Terminal mode

From the repository directory:

```bash
python3 database.py
python3 main.py
```

Terminal mode uses Python's standard library and the same SQLite database.

## Data and current limits

Data is stored in `fitness.db`, relative to the directory where the program starts. The repository currently includes a database file; `database.py` creates missing tables and preserves existing records. Use a local copy if you want to experiment without altering that file.

This is a single-user local application with no account system. The two numeric fields are reused for lifting and track workouts; separate units and exercise types are not yet modeled. The current browser history groups entries by session name, so reusing a name can combine separate sessions in the display.

The API also needs stronger checks for nonexistent sessions and exercise IDs. These limits and the verification scope are recorded in [the status review](docs/PROJECT_STATUS.md).

## Repository guide

| File | Purpose |
| --- | --- |
| `index.html` | Browser interface and API requests |
| `api.py` | FastAPI routes and request models |
| `database.py` | SQLite table initialization |
| `main.py` | Terminal interface |
| `requirements.txt` | Direct Python runtime dependencies |
| `docs/PROJECT_STATUS.md` | Verified workflows and remaining work |
