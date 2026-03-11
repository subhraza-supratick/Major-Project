from datetime import datetime, timedelta
from models import db


class VendorOrder(db.Model):
    """Vendor Order model for provider bulk orders from vendors"""
    
    __tablename__ = 'vendor_orders'
    
    order_id = db.Column(db.Integer, primary_key=True)
    provider_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False, index=True)
    vendor_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False, index=True)
    vendor_item_id = db.Column(db.Integer, db.ForeignKey('vendor_items.item_id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    order_status = db.Column(db.String(20), default='Pending', nullable=False)  # Pending, Confirmed, Delivered, Cancelled, Rejected
    transaction_id = db.Column(db.String(100), nullable=True)  # UPI Transaction ID
    payment_screenshot = db.Column(db.String(255), nullable=True)  # Payment proof screenshot
    delivery_date = db.Column(db.Date, nullable=False)  # Delivery date
    delivery_time_slot = db.Column(db.String(20), nullable=False)  # Time slot (e.g., "14:00-14:30")
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    provider = db.relationship('User', foreign_keys=[provider_id], backref='vendor_orders_placed')
    vendor = db.relationship('User', foreign_keys=[vendor_id], backref='vendor_orders_received')
    vendor_item = db.relationship('VendorItem', backref='orders')
    
    def __repr__(self):
        return f'<VendorOrder {self.order_id} - Provider:{self.provider_id} Vendor:{self.vendor_id}>'
    
    @property
    def formatted_total(self):
        """Return formatted total amount"""
        return f"₹{self.total_amount:.2f}"
    
    @property
    def is_delivered(self):
        """Check if order is delivered"""
        return self.order_status == 'Delivered'
    
    def to_dict(self):
        """Convert order to dictionary"""
        return {
            'order_id': self.order_id,
            'provider_id': self.provider_id,
            'vendor_id': self.vendor_id,
            'vendor_item_id': self.vendor_item_id,
            'quantity': self.quantity,
            'unit_price': self.unit_price,
            'total_amount': self.total_amount,
            'order_status': self.order_status,
            'delivery_date': self.delivery_date.isoformat() if self.delivery_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
