"""
Migration script to add profile_picture column to users table
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from models import db
from sqlalchemy import text

def add_profile_picture():
    """Add profile_picture column to users table"""
    app = create_app()
    
    with app.app_context():
        try:
            db.session.execute(text('ALTER TABLE users ADD COLUMN profile_picture VARCHAR(255)'))
            db.session.commit()
            print("Added 'profile_picture' column to users table successfully!")
            
        except Exception as e:
            db.session.rollback()
            print(f"Migration error: {e}")
            print("Note: Column may already exist.")

if __name__ == '__main__':
    add_profile_picture()
