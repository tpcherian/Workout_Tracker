import sqlite3
from datetime import datetime, timedelta, timezone

def get_or_create_session():
    """
    Check if a recent session exists (within last hour).
    If yes, return that session ID. Otherwise, create a new session.
    """
    conn = sqlite3.connect('fitness.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT id, date, name FROM workouts ORDER BY id DESC LIMIT 1')
    last_workout = cursor.fetchone()
    
    if last_workout:
        workout_id, workout_date_str, workout_name = last_workout
        last_time = datetime.strptime(workout_date_str, '%Y-%m-%d %H:%M:%S')
        # Make last_time timezone-aware (assume UTC)
        last_time = last_time.replace(tzinfo=timezone.utc)
        current_time = datetime.now(timezone.utc)
        
        if current_time - last_time < timedelta(hours=1):
            print(f"\nContinuing session: {workout_name}")
            print(f"Session started: {workout_date_str}")
            conn.close()
            return workout_id
    
    print("\nStarting new workout session")
    new_name = input("Session name (e.g., Upper Body, Track Practice): ").strip()
    
    if not new_name:
        new_name = "General Workout"
    
    cursor.execute('INSERT INTO workouts (name) VALUES (?)', (new_name,))
    new_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return new_id

def add_exercise(workout_id, name, reps, weight):
    """Add an exercise entry to the specified workout session."""
    conn = sqlite3.connect('fitness.db')
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO exercises (workout_id, exercise_name, reps, weight) VALUES (?, ?, ?, ?)', 
        (workout_id, name, reps, weight)
    )
    conn.commit()
    conn.close()
    print(f"Logged: {name} - {reps} x {weight}")

def view_history():
    """Display all workout history grouped by session."""
    conn = sqlite3.connect('fitness.db')
    cursor = conn.cursor()
    
    query = '''
        SELECT exercises.id, workouts.date, workouts.name, 
               exercises.exercise_name, exercises.reps, exercises.weight
        FROM workouts
        JOIN exercises ON workouts.id = exercises.workout_id
        ORDER BY workouts.date DESC, exercises.id DESC
    '''
    
    cursor.execute(query)
    rows = cursor.fetchall()
    
    if not rows:
        print("\nNo workout history found.")
        conn.close()
        return
    
    # This ensures a clear gap before the history starts
    print("\n")
    print("WORKOUT HISTORY")
    #print("-"*30)
    
    current_session_time = ""
    
    for row in rows:
        ex_id, session_date, session_name, exercise_name, reps, weight = row
        
        # New Session Header
        if session_date != current_session_time:
            print(f" [{session_date}] {session_name}")
            print("--------------------------------------------------")
            current_session_time = session_date
        
        # Individual Exercise Lines
        print(f"  ID {ex_id:3d} | {exercise_name:18s} | {reps:3d} x {weight:5.1f}")
    
    # print("\n") # Gap at the end
    conn.close()

def view_sessions():
    """Display all workout sessions with exercise counts."""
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
    sessions = cursor.fetchall()
    
    if not sessions:
        print("\nNo sessions found.")
        conn.close()
        return
    
    #print("\n" + "="*70)
    print("WORKOUT SESSIONS")
    #print("="*70)

    for session_id, session_date, session_name, ex_count in sessions:
        print(f"Session ID {session_id:3d} | [{session_date}] {session_name} ({ex_count} exercises)")
    
    #print("="*70)
    conn.close()

def update_exercise(ex_id, reps, weight):
    """Update reps and weight for a specific exercise entry."""
    conn = sqlite3.connect('fitness.db')
    cursor = conn.cursor()
    
    # Check if exercise exists
    cursor.execute('SELECT id FROM exercises WHERE id = ?', (ex_id,))
    if not cursor.fetchone():
        print(f"\nError: No exercise found with ID {ex_id}")
        conn.close()
        return
    
    cursor.execute('UPDATE exercises SET reps = ?, weight = ? WHERE id = ?', 
                   (reps, weight, ex_id))
    conn.commit()
    conn.close()
    print(f"\nUpdated exercise ID {ex_id}")

def update_exercise_name(ex_id, new_name):
    """Update the name of a specific exercise."""
    conn = sqlite3.connect('fitness.db')
    cursor = conn.cursor()
    
    # Check if exercise exists
    cursor.execute('SELECT id FROM exercises WHERE id = ?', (ex_id,))
    if not cursor.fetchone():
        print(f"\nError: No exercise found with ID {ex_id}")
        conn.close()
        return
    
    cursor.execute('UPDATE exercises SET exercise_name = ? WHERE id = ?', (new_name, ex_id))
    conn.commit()
    conn.close()
    print(f"\nUpdated exercise ID {ex_id} name to: {new_name}")

def update_session_name(session_id, new_name):
    """Update the name of a workout session."""
    conn = sqlite3.connect('fitness.db')
    cursor = conn.cursor()
    
    # Check if session exists
    cursor.execute('SELECT id FROM workouts WHERE id = ?', (session_id,))
    if not cursor.fetchone():
        print(f"\nError: No session found with ID {session_id}")
        conn.close()
        return
    
    cursor.execute('UPDATE workouts SET name = ? WHERE id = ?', (new_name, session_id))
    conn.commit()
    conn.close()
    print(f"\nUpdated session ID {session_id} to: {new_name}")

def delete_exercise(ex_id):
    """Delete a specific exercise entry."""
    conn = sqlite3.connect('fitness.db')
    cursor = conn.cursor()
    
    # Check if exercise exists
    cursor.execute('SELECT id FROM exercises WHERE id = ?', (ex_id,))
    if not cursor.fetchone():
        print(f"\nError: No exercise found with ID {ex_id}")
        conn.close()
        return
    
    cursor.execute('DELETE FROM exercises WHERE id = ?', (ex_id,))
    conn.commit()
    conn.close()
    print(f"\nDeleted exercise ID {ex_id}")

def delete_session(session_id):
    """Delete an entire workout session and all its exercises."""
    conn = sqlite3.connect('fitness.db')
    cursor = conn.cursor()
    
    # Check if session exists
    cursor.execute('SELECT id FROM workouts WHERE id = ?', (session_id,))
    if not cursor.fetchone():
        print(f"\nError: No session found with ID {session_id}")
        conn.close()
        return
    
    # Count exercises in this session
    cursor.execute('SELECT COUNT(*) FROM exercises WHERE workout_id = ?', (session_id,))
    exercise_count = cursor.fetchone()[0]
    
    # Delete all exercises in the session first
    cursor.execute('DELETE FROM exercises WHERE workout_id = ?', (session_id,))
    
    # Delete the session itself
    cursor.execute('DELETE FROM workouts WHERE id = ?', (session_id,))
    
    conn.commit()
    conn.close()
    print(f"\nDeleted session ID {session_id} and {exercise_count} associated exercises")

def clean_empty_sessions():
    """Remove workout sessions that have no exercises."""
    conn = sqlite3.connect('fitness.db')
    cursor = conn.cursor()
    
    # Find sessions with no exercises
    query = '''
        SELECT workouts.id, workouts.name
        FROM workouts
        LEFT JOIN exercises ON workouts.id = exercises.workout_id
        WHERE exercises.id IS NULL
    '''
    
    cursor.execute(query)
    empty_sessions = cursor.fetchall()
    
    if not empty_sessions:
        print("\nNo empty sessions found.")
        conn.close()
        return
    
    print(f"\nFound {len(empty_sessions)} empty sessions:")
    for session_id, session_name in empty_sessions:
        print(f"  Session ID {session_id}: {session_name}")
    
    # Delete empty sessions
    cursor.execute('''
        DELETE FROM workouts
        WHERE id NOT IN (SELECT DISTINCT workout_id FROM exercises)
    ''')
    
    conn.commit()
    deleted_count = cursor.rowcount
    conn.close()
    
    print(f"\nCleaned up {deleted_count} empty sessions")

def main():
    
    """Main application loop."""
    while True:
        # Added a newline at the start for visual separation
        print("\nWORKOUT TRACKER")
        print("1. Log Exercise")
        print("2. View History")
        print("3. Edit Entry")
        print("4. Delete Entry")
        print("5. Clean Empty Sessions")
        print("6. Exit")
        
        choice = input("\nSelect option: ").strip()
        
        if choice == '1':
            session_id = get_or_create_session()
            print("\nEnter exercises (type 'done' when finished)")
            
            while True:
                exercise_name = input("\nExercise name: ").strip()
                
                if exercise_name.lower() == 'done':
                    break
                
                if not exercise_name:
                    print("Exercise name cannot be empty")
                    continue
                
                try:
                    reps = int(input("Reps/Distance: "))
                    weight = float(input("Weight/Time: "))
                    add_exercise(session_id, exercise_name, reps, weight)
                except ValueError:
                    print("Invalid input. Please enter numbers for reps and weight.")
        
        elif choice == '2':
            view_history()
        
        elif choice == '3':
            print("\nWhat would you like to edit?")
            print("1. Edit exercise (reps/weight)")
            print("2. Edit exercise name")
            print("3. Edit session name")
            
            edit_choice = input("\nSelect option: ").strip()
            
            if edit_choice == '1':
                view_history()
                try:
                    ex_id = int(input("\nEnter exercise ID to edit: "))
                    new_reps = int(input("New reps: "))
                    new_weight = float(input("New weight: "))
                    update_exercise(ex_id, new_reps, new_weight)
                except ValueError:
                    print("Invalid input. Please enter valid numbers.")
            
            elif edit_choice == '2':
                view_history()
                try:
                    ex_id = int(input("\nEnter exercise ID to edit: "))
                    new_name = input("New exercise name: ").strip()
                    
                    if not new_name:
                        print("Exercise name cannot be empty")
                    else:
                        update_exercise_name(ex_id, new_name)
                except ValueError:
                    print("Invalid input. Please enter a valid exercise ID.")
            
            elif edit_choice == '3':
                view_sessions()
                try:
                    session_id = int(input("\nEnter session ID to edit: "))
                    new_name = input("New session name: ").strip()
                    
                    if not new_name:
                        print("Session name cannot be empty")
                    else:
                        update_session_name(session_id, new_name)
                except ValueError:
                    print("Invalid input. Please enter a valid session ID.")
            
            else:
                print("Invalid option. Please select 1, 2, or 3.")
        
        elif choice == '4':
            print("\nWhat would you like to delete?")
            print("1. Delete single exercise")
            print("2. Delete entire session")
            
            delete_choice = input("\nSelect option: ").strip()
            
            if delete_choice == '1':
                view_history()
                try:
                    ex_id = int(input("\nEnter exercise ID to delete: "))
                    confirm = input(f"Confirm deletion of exercise ID {ex_id}? (y/n): ").strip().lower()
                    
                    if confirm == 'y':
                        delete_exercise(ex_id)
                    else:
                        print("Deletion cancelled")
                except ValueError:
                    print("Invalid input. Please enter a valid ID.")
            
            elif delete_choice == '2':
                view_sessions()
                try:
                    session_id = int(input("\nEnter session ID to delete: "))
                    confirm = input(f"Confirm deletion of entire session ID {session_id}? (y/n): ").strip().lower()
                    
                    if confirm == 'y':
                        delete_session(session_id)
                    else:
                        print("Deletion cancelled")
                except ValueError:
                    print("Invalid input. Please enter a valid session ID.")
            
            else:
                print("Invalid option. Please select 1 or 2.")
        
        elif choice == '5':
            clean_empty_sessions()
        
        elif choice == '6':
            print("\nExiting workout tracker")
            break
        
        else:
            print("\nInvalid option. Please select 1-6.")

if __name__ == "__main__":
    main()