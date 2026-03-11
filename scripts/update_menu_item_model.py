"""
Migration script to add source tracking to menu items
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from models import db

app = create_app('development')

with app.app_context():
    # Add new columns to menu_items table
    with db.engine.connect() as connection:
        try:
            # Add source_type column (vendor or custom)
            connection.execute(db.text("""
                ALTER TABLE menu_items 
                ADD COLUMN source_type VARCHAR(20) DEFAULT 'custom'
            """))
            connection.commit()
            print("✓ Added source_type column")
        except Exception as e:
            print(f"source_type column might already exist: {e}")
        
        try:
            # Add vendor_item_id column (reference to vendor item if sourced from vendor)
            connection.execute(db.text("""
                ALTER TABLE menu_items 
                ADD COLUMN vendor_item_id INTEGER
            """))
            connection.commit()
            print("✓ Added vendor_item_id column")
        except Exception as e:
            print(f"vendor_item_id column might already exist: {e}")
        
        try:
            # Add food_type column
            connection.execute(db.text("""
                ALTER TABLE menu_items 
                ADD COLUMN food_type VARCHAR(10) DEFAULT 'veg'
            """))
            connection.commit()
            print("✓ Added food_type column")
        except Exception as e:
            print(f"food_type column might already exist: {e}")
    
    print("\n✅ Menu item model updated successfully!")
