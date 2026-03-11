"""Migration script to rename payment_qr to upi_id"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from models import db

app = create_app('development')

with app.app_context():
    with db.engine.connect() as connection:
        # Rename column from payment_qr to upi_id
        connection.execute(db.text("ALTER TABLE users RENAME COLUMN payment_qr TO upi_id"))
        connection.commit()
        print("Successfully renamed payment_qr column to upi_id")
