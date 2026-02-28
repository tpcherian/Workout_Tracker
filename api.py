import sqlite3
from typing import Optional
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

# This is CRITICAL - allows your HTML page to talk to the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "Workout API is Online"}

@app.get("/history")
def get_history_api():
    try:
        conn = sqlite3.connect('fitness.db')
        cursor = conn.cursor()
        
        query = '''
            SELECT exercises.id, workouts.date, workouts.name, 
                   exercises.exercise_name, exercises.reps, exercises.weight
            FROM workouts
            JOIN exercises ON workouts.id = exercises.workout_id
            ORDER BY workouts.date DESC
        '''
        
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        
        history = []
        for row in rows:
            history.append({
                "id": row[0],
                "date": row[1],
                "session": row[2],
                "exercise": row[3],
                "reps": row[4],
                "weight": row[5]
            })
        
        return {"workout_history": history}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- Pydantic Models ---
class SessionCreate(BaseModel):
    session_name: str

class ExerciseLog(BaseModel):
    session_id: int
    exercise_name: str
    reps: int
    weight: float

class ExerciseUpdate(BaseModel):
    reps: int
    weight: float

class ExerciseNameUpdate(BaseModel):
    exercise_name: str

class SessionNameUpdate(BaseModel):
    session_name: str

# --- Endpoints ---

@app.get("/current-session")
def get_current_session():
    try:
        conn = sqlite3.connect('fitness.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, date, name FROM workouts ORDER BY id DESC LIMIT 1')
        last_workout = cursor.fetchone()
        
        if last_workout:
            workout_id, workout_date_str, workout_name = last_workout
            last_time = datetime.strptime(workout_date_str, '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc)
            current_time = datetime.now(timezone.utc)
            
            if current_time - last_time < timedelta(hours=1):
                conn.close()
                return {"session_id": workout_id, "session_name": workout_name}
                
        conn.close()
        return {"session_id": None, "session_name": None}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/sessions")
def create_session(session: SessionCreate):
    try:
        conn = sqlite3.connect('fitness.db')
        cursor = conn.cursor()
        cursor.execute('INSERT INTO workouts (name) VALUES (?)', (session.session_name,))
        new_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return {"session_id": new_id, "session_name": session.session_name}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/log")
def log_exercise(exercise: ExerciseLog):
    try:
        conn = sqlite3.connect('fitness.db')
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO exercises (workout_id, exercise_name, reps, weight) VALUES (?, ?, ?, ?)', 
            (exercise.session_id, exercise.exercise_name, exercise.reps, exercise.weight)
        )
        conn.commit()
        conn.close()
        return {"message": "Exercise logged successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/sessions")
def get_sessions():
    try:
        conn = sqlite3.connect('fitness.db')
        cursor = conn.cursor()
        query = '''
            SELECT workouts.id, workouts.date, workouts.name, COUNT(exercises.id) as exercise_count
            FROM workouts
            LEFT JOIN exercises ON workouts.id = exercises.workout_id
            GROUP BY workouts.id
            ORDER BY workouts.date DESC
        '''
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        
        sessions = []
        for row in rows:
            sessions.append({
                "id": row[0],
                "date": row[1],
                "name": row[2],
                "exercise_count": row[3]
            })
        return {"sessions": sessions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/exercises/{id}")
def update_exercise(id: int, exercise: ExerciseUpdate):
    try:
        conn = sqlite3.connect('fitness.db')
        cursor = conn.cursor()
        cursor.execute('UPDATE exercises SET reps = ?, weight = ? WHERE id = ?', 
                       (exercise.reps, exercise.weight, id))
        conn.commit()
        conn.close()
        return {"message": "Exercise updated successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/exercises/{id}/name")
def update_exercise_name(id: int, exercise: ExerciseNameUpdate):
    try:
        conn = sqlite3.connect('fitness.db')
        cursor = conn.cursor()
        cursor.execute('UPDATE exercises SET exercise_name = ? WHERE id = ?', 
                       (exercise.exercise_name, id))
        conn.commit()
        conn.close()
        return {"message": "Exercise name updated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/sessions/{id}")
def update_session_name(id: int, session: SessionNameUpdate):
    try:
        conn = sqlite3.connect('fitness.db')
        cursor = conn.cursor()
        cursor.execute('UPDATE workouts SET name = ? WHERE id = ?', 
                       (session.session_name, id))
        conn.commit()
        conn.close()
        return {"message": "Session name updated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/exercises/{id}")
def delete_exercise(id: int):
    try:
        conn = sqlite3.connect('fitness.db')
        cursor = conn.cursor()
        cursor.execute('DELETE FROM exercises WHERE id = ?', (id,))
        conn.commit()
        conn.close()
        return {"message": "Exercise deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/sessions/{id}")
def delete_session(id: int):
    try:
        conn = sqlite3.connect('fitness.db')
        cursor = conn.cursor()
        cursor.execute('DELETE FROM exercises WHERE workout_id = ?', (id,))
        cursor.execute('DELETE FROM workouts WHERE id = ?', (id,))
        conn.commit()
        conn.close()
        return {"message": "Session deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/cleanup")
def cleanup_empty_sessions():
    try:
        conn = sqlite3.connect('fitness.db')
        cursor = conn.cursor()
        cursor.execute('''
            DELETE FROM workouts
            WHERE id NOT IN (SELECT DISTINCT workout_id FROM exercises)
        ''')
        deleted_count = cursor.rowcount
        conn.commit()
        conn.close()
        return {"message": f"Cleaned up {deleted_count} empty sessions"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))