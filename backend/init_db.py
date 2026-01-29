import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

def init_db():
    try:
        # Connect to MySQL Server (without specifying DB first to create it)
        conn = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD")
        )
        cursor = conn.cursor()

        # Read Schema
        with open('backend/db_schema.sql', 'r') as f:
            schema = f.read()

        # Execute Schema (split by ;)
        commands = schema.split(';')
        for command in commands:
            if command.strip():
                try:
                    cursor.execute(command)
                except mysql.connector.Error as err:
                    if "Database exists" in str(err):
                        print("Database already exists (safe to ignore).")
                    else:
                        print(f"Error executing command: {err}")
        
        conn.commit()
        print("Database initialized successfully!")
        
        cursor.close()
        conn.close()

    except Exception as e:
        print(f"Failed to initialize database: {e}")

if __name__ == "__main__":
    init_db()
