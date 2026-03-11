"""
Migration script to add food_type column to vendor_items table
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
            # Add food_type column (veg/non-veg)
            with db.engine.connect() as connection:
                connection.execute(db.text(
                    "ALTER TABLE vendor_items ADD COLUMN food_type VARCHAR(10) DEFAULT 'veg' NOT NULL"
                ))
                connection.commit()
            
            print("✓ Successfully added food_type column to vendor_items")
            
        except Exception as e:
            print(f"Migration error: {e}")
            print("Note: If column already exists, you can ignore this error")

if __name__ == '__main__':
    migrate()
