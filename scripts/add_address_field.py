"""
Migration script to add address column to users table
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from models import db

def migrate():
    app = create_app()
    
    with app.app_context():
        try:
            # Add address column
            with db.engine.connect() as connection:
                connection.execute(db.text(
                    "ALTER TABLE users ADD COLUMN address TEXT"
                ))
                connection.commit()
            
            print("Successfully added address column to users table")
            
        except Exception as e:
            print(f"Migration error: {e}")
            print("Note: If column already exists, you can ignore this error")

if __name__ == '__main__':
    migrate()
