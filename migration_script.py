import sqlite3
from database import db
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def migrate_from_sqlite():
    """Migrate data from SQLite to MongoDB Atlas"""
    print("Starting migration from SQLite to MongoDB Atlas...")
    
    try:
        # Connect to SQLite
        sqlite_conn = sqlite3.connect('database.db')
        sqlite_conn.row_factory = sqlite3.Row
        
        # Check if SQLite database exists and has data
        try:
            users = sqlite_conn.execute('SELECT * FROM users').fetchall()
            predictions = sqlite_conn.execute('SELECT * FROM predictions').fetchall()
            
            print(f"Found {len(users)} users and {len(predictions)} predictions in SQLite database")
            
        except sqlite3.OperationalError:
            print("No existing SQLite database found or tables don't exist.")
            sqlite_conn.close()
            return
        
        # Migrate users
        migrated_users = 0
        for user in users:
            try:
                # Check if user already exists in MongoDB
                existing_user = db.get_user_by_email(user['email'])
                if not existing_user:
                    db.create_user(user['fullname'], user['email'], user['password'])
                    migrated_users += 1
                    print(f"✓ Migrated user: {user['email']}")
                else:
                    print(f"- User already exists: {user['email']}")
            except Exception as e:
                print(f"✗ Error migrating user {user['email']}: {e}")
        
        # Migrate predictions
        migrated_predictions = 0
        for pred in predictions:
            try:
                # Note: We'll need to map old user IDs to new MongoDB user IDs
                # For now, we'll skip predictions as user IDs have changed
                print(f"- Skipping prediction (user ID mapping required): {pred['crop']}")
            except Exception as e:
                print(f"✗ Error migrating prediction: {e}")
        
        sqlite_conn.close()
        
        print(f"\nMigration completed!")
        print(f"✓ Migrated {migrated_users} users")
        print(f"⚠ Note: Predictions were skipped due to user ID changes")
        print("You may need to manually recreate predictions for existing users")
        
    except Exception as e:
        print(f"Migration failed: {e}")

def test_mongodb_connection():
    """Test MongoDB Atlas connection"""
    try:
        # Test the connection by trying to access the database
        test_user = db.get_user_by_email("test@example.com")
        print("✓ MongoDB Atlas connection successful!")
        return True
    except Exception as e:
        print(f"✗ MongoDB Atlas connection failed: {e}")
        print("Please check your .env file and MongoDB Atlas configuration")
        return False

if __name__ == "__main__":
    print("RootLogic SQLite to MongoDB Atlas Migration Tool")
    print("=" * 50)
    
    # Test connection first
    if test_mongodb_connection():
        migrate_from_sqlite()
    else:
        print("\nPlease fix the MongoDB connection before running migration.")
        print("Check the README_MONGODB_SETUP.md file for setup instructions.") 