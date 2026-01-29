import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

def update_db():
    try:
        conn = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME", "song_db")
        )
        cursor = conn.cursor()

        print("🔄 Updating Database Schema...")
        
        # Add media_link column if it doesn't exist
        try:
            cursor.execute("ALTER TABLE songs ADD COLUMN media_link VARCHAR(500);")
            print("✅ Added 'media_link' column to 'songs' table.")
        except mysql.connector.Error as err:
            if "Duplicate column" in str(err):
                print("⚠️ Column 'media_link' already exists.")
            else:
                print(f"❌ Error adding column: {err}")

        conn.commit()
        cursor.close()
        conn.close()

    except Exception as e:
        print(f"❌ Database Connection Failed: {e}")

if __name__ == "__main__":
    update_db()
