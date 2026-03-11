"""
Migration script to create vendor_orders table
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from models import db

def create_vendor_orders_table():
    """Create vendor_orders table"""
    app = create_app()
    
    with app.app_context():
        try:
            db.create_all()
            print("vendor_orders table created successfully!")
            
        except Exception as e:
            print(f"Migration error: {e}")

if __name__ == '__main__':
    create_vendor_orders_table()
