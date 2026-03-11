"""
Migration script to update vendor_items table:
- Remove category column
- Add image_url column
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from models import db
from sqlalchemy import text

def migrate_vendor_items():
    """Migrate vendor_items table schema"""
    app = create_app()
    
    with app.app_context():
        try:
            # Check if image_url already exists
            result = db.session.execute(text("PRAGMA table_info(vendor_items)")).fetchall()
            columns = [row[1] for row in result]
            
            if 'image_url' not in columns:
                db.session.execute(text('ALTER TABLE vendor_items ADD COLUMN image_url VARCHAR(255)'))
                print("Added 'image_url' column to vendor_items table")
            else:
                print("'image_url' column already exists")
            
            # Check if category exists
            if 'category' in columns:
                # Drop category index first
                try:
                    db.session.execute(text('DROP INDEX IF EXISTS ix_vendor_items_category'))
                    print("Dropped category index")
                except:
                    pass
                
                # Remove category column (SQLite limitation - recreate table)
                db.session.execute(text('''
                    CREATE TABLE vendor_items_new (
                        item_id INTEGER PRIMARY KEY,
                        vendor_id INTEGER NOT NULL,
                        name VARCHAR(100) NOT NULL,
                        image_url VARCHAR(255),
                        bulk_price FLOAT NOT NULL,
                        min_order_quantity INTEGER NOT NULL DEFAULT 10,
                        description TEXT,
                        availability_status BOOLEAN NOT NULL DEFAULT 1,
                        created_at DATETIME NOT NULL,
                        updated_at DATETIME NOT NULL,
                        FOREIGN KEY (vendor_id) REFERENCES users(user_id)
                    )
                '''))
                
                db.session.execute(text('''
                    INSERT INTO vendor_items_new 
                    SELECT item_id, vendor_id, name, image_url, bulk_price, min_order_quantity, 
                           description, availability_status, created_at, updated_at
                    FROM vendor_items
                '''))
                
                db.session.execute(text('DROP TABLE vendor_items'))
                db.session.execute(text('ALTER TABLE vendor_items_new RENAME TO vendor_items'))
                
                print("Removed 'category' column from vendor_items table")
            else:
                print("'category' column already removed")
            
            db.session.commit()
            print("Database migration completed successfully!")
            
        except Exception as e:
            db.session.rollback()
            print(f"Migration error: {e}")

if __name__ == '__main__':
    migrate_vendor_items()
