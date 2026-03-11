"""
Migration script to add preparation_hours to vendor_items 
and update vendor_orders delivery fields
"""

import sys
sys.path.insert(0, 'd:\\Major projecct\\canteen-MS')

from run import app
from models import db

def migrate():
    with app.app_context():
        try:
            # Add preparation_hours column to vendor_items
            with db.engine.connect() as conn:
                conn.execute(db.text("""
                    ALTER TABLE vendor_items 
                    ADD COLUMN preparation_hours INTEGER DEFAULT 24 NOT NULL
                """))
                conn.commit()
            print("Added preparation_hours to vendor_items")
            
            # Modify vendor_orders table
            with db.engine.connect() as conn:
                conn.execute(db.text("""
                    CREATE TABLE vendor_orders_new (
                        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        provider_id INTEGER NOT NULL,
                        vendor_id INTEGER NOT NULL,
                        vendor_item_id INTEGER NOT NULL,
                        quantity INTEGER NOT NULL,
                        unit_price FLOAT NOT NULL,
                        total_amount FLOAT NOT NULL,
                        order_status VARCHAR(20) DEFAULT 'Pending' NOT NULL,
                        delivery_date DATE NOT NULL,
                        delivery_time_slot VARCHAR(20) NOT NULL,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL,
                        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL,
                        FOREIGN KEY (provider_id) REFERENCES users(user_id),
                        FOREIGN KEY (vendor_id) REFERENCES users(user_id),
                        FOREIGN KEY (vendor_item_id) REFERENCES vendor_items(item_id)
                    )
                """))
                
                # Copy existing data (if any)
                conn.execute(db.text("""
                    INSERT INTO vendor_orders_new 
                    (order_id, provider_id, vendor_id, vendor_item_id, quantity, 
                     unit_price, total_amount, order_status, delivery_date, 
                     delivery_time_slot, created_at, updated_at)
                    SELECT order_id, provider_id, vendor_id, vendor_item_id, quantity,
                           unit_price, total_amount, order_status, 
                           DATE(delivery_date), '00:00-00:30',
                           created_at, updated_at
                    FROM vendor_orders
                """))
                
                # Drop old table and rename new one
                conn.execute(db.text("DROP TABLE vendor_orders"))
                conn.execute(db.text("ALTER TABLE vendor_orders_new RENAME TO vendor_orders"))
                conn.commit()
            
            print("Updated vendor_orders table with delivery_date and delivery_time_slot")
            print("Migration completed successfully!")
            
        except Exception as e:
            print(f"Migration failed: {e}")
            db.session.rollback()

if __name__ == '__main__':
    migrate()
