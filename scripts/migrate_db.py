#!/usr/bin/env python3
"""
Migration script to add state and city columns to users table
"""
import os
import sys
import sqlite3

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def migrate_database():
    """Add state and city columns to users table"""
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'instance', 'canteen.db')
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if columns already exist
        cursor.execute("PRAGMA table_info(users)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'state' not in columns:
            cursor.execute('ALTER TABLE users ADD COLUMN state VARCHAR(100)')
            print("Added 'state' column to users table")
        else:
            print("'state' column already exists")
            
        if 'city' not in columns:
            cursor.execute('ALTER TABLE users ADD COLUMN city VARCHAR(100)')
            print("Added 'city' column to users table")
        else:
            print("'city' column already exists")
        
        # Migrate existing location data to city
        cursor.execute("UPDATE users SET city = location WHERE city IS NULL AND location IS NOT NULL")
        print("Migrated existing location data to city column")
        
        conn.commit()
        conn.close()
        print("Database migration completed successfully!")
        
    except Exception as e:
        print(f"Migration error: {e}")

if __name__ == "__main__":
    migrate_database()