import os
import sys
import subprocess
import time
from datetime import datetime, timedelta

def check_windows_tasks():
    """Check for scheduled tasks that might be modifying the database"""
    print("\n=== Checking Windows Scheduled Tasks ===")
    try:
        # List all scheduled tasks
        result = subprocess.run(['schtasks', '/query', '/fo', 'LIST', '/v'], 
                              capture_output=True, text=True, check=True)
        tasks = result.stdout.split('\n\n')
        
        # Look for tasks that might be related to our project
        relevant_tasks = []
        for task in tasks:
            if 'python' in task.lower() and ('manage.py' in task.lower() or 'e commere' in task.lower()):
                relevant_tasks.append(task)
        
        if relevant_tasks:
            print("Found potentially relevant scheduled tasks:")
            for task in relevant_tasks:
                print("\n" + "="*80)
                print(task)
        else:
            print("No relevant scheduled tasks found.")
    except Exception as e:
        print(f"Error checking scheduled tasks: {e}")

def check_recent_file_changes():
    """Check for recent changes to Python files that might affect stock"""
    print("\n=== Checking for recent file changes ===")
    try:
        # Look for Python files modified in the last 7 days
        one_week_ago = datetime.now() - timedelta(days=7)
        for root, dirs, files in os.walk('.'):
            # Skip virtual environment and other non-relevant directories
            if 'venv' in root or '__pycache__' in root or '.git' in root:
                continue
                
            for file in files:
                if file.endswith('.py'):
                    filepath = os.path.join(root, file)
                    mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
                    if mtime > one_week_ago:
                        print(f"Modified {mtime}: {filepath}")
    except Exception as e:
        print(f"Error checking file changes: {e}")

def check_db_connections():
    """Check for active database connections"""
    print("\n=== Checking database connections ===")
    try:
        # This is a simple check - might need adjustment based on your DB
        import sqlite3
        db_path = os.path.join(os.getcwd(), 'db.sqlite3')
        if os.path.exists(db_path):
            print(f"SQLite database found at: {db_path}")
            # Check if the database is locked (being used by another process)
            try:
                conn = sqlite3.connect(db_path, timeout=1.0)
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                print("Successfully connected to the database.")
                conn.close()
            except sqlite3.OperationalError as e:
                print(f"Database is locked or in use: {e}")
    except Exception as e:
        print(f"Error checking database: {e}")

if __name__ == "__main__":
    print("=== Stock Change Investigation Tool ===")
    print(f"Current time: {datetime.now()}")
    
    check_windows_tasks()
    check_recent_file_changes()
    check_db_connections()
    
    print("\n=== Next Steps ===")
    print("1. Run 'python manage.py monitor_stock' to track stock changes in real-time")
    print("2. Check the 'stock_changes.log' and 'stock_debug.log' files for detailed logs")
    print("3. Look for any automated processes that might be modifying the database")
    print("4. Check if any browser extensions or external tools are accessing your site")
    print("\nIf you still can't find the issue, consider adding database triggers "
          "to log all stock changes directly in the database.")
