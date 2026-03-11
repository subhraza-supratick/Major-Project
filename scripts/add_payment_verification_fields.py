"""Migration script to add payment verification fields"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from models import db

app = create_app('development')

with app.app_context():
    with db.engine.connect() as connection:
        # Add transaction_id field
        connection.execute(db.text("ALTER TABLE vendor_orders ADD COLUMN transaction_id VARCHAR(100)"))
        # Add payment_screenshot field
        connection.execute(db.text("ALTER TABLE vendor_orders ADD COLUMN payment_screenshot VARCHAR(255)"))
        connection.commit()
        print("Successfully added transaction_id and payment_screenshot fields")
