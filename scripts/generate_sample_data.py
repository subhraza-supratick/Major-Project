"""
Generate sample order data for ML training
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from models import db
from models.user import User
from models.menu_item import MenuItem
from models.order import Order
from models.order_detail import OrderDetail
from datetime import datetime, timedelta
import random

app = create_app('development')

with app.app_context():
    print("Generating sample order data...")
    
    # Get existing users and menu items
    users = User.query.filter_by(role='user').all()
    providers = User.query.filter_by(role='provider').all()
    menu_items = MenuItem.query.filter_by(availability_status=True).all()
    
    if not users or not providers or not menu_items:
        print("Need users, providers, and menu items first!")
        sys.exit(1)
    
    print(f"Found {len(users)} users, {len(providers)} providers, {len(menu_items)} menu items")
    
    # Generate 50 orders over the past 30 days
    orders_created = 0
    for i in range(50):
        try:
            # Random date in past 30 days
            days_ago = random.randint(0, 30)
            hours_ago = random.randint(8, 20)  # Between 8 AM and 8 PM
            order_date = datetime.now() - timedelta(days=days_ago, hours=hours_ago)
            
            # Random user and provider
            user = random.choice(users)
            provider = random.choice(providers)
            
            # Random items (1-5 items per order)
            num_items = random.randint(1, 5)
            selected_items = random.sample(menu_items, min(num_items, len(menu_items)))
            
            # Calculate total
            total = sum(item.price * random.randint(1, 3) for item in selected_items)
            
            # Create order
            order = Order(
                user_id=user.user_id,
                provider_id=provider.user_id,
                token_number=f"TKN-{1000 + i}",
                total_amount=total,
                order_status='Completed',
                created_at=order_date,
                updated_at=order_date
            )
            db.session.add(order)
            db.session.flush()
            
            # Create order details
            for item in selected_items:
                quantity = random.randint(1, 3)
                detail = OrderDetail(
                    order_id=order.order_id,
                    item_id=item.item_id,
                    quantity=quantity,
                    subtotal=item.price * quantity
                )
                db.session.add(detail)
            
            orders_created += 1
            
        except Exception as e:
            print(f"Error creating order {i}: {e}")
            continue
    
    db.session.commit()
    print(f"✓ Successfully created {orders_created} sample orders!")
    print(f"Total orders in database: {Order.query.count()}")
    print(f"Completed orders: {Order.query.filter_by(order_status='Completed').count()}")
