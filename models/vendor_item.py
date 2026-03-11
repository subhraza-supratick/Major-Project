from datetime import datetime
from models import db


class VendorItem(db.Model):
    """Vendor Item model for bulk food items supplied by vendors"""
    
    __tablename__ = 'vendor_items'
    
    item_id = db.Column(db.Integer, primary_key=True)
    vendor_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    image_url = db.Column(db.String(255), nullable=True)
    bulk_price = db.Column(db.Float, nullable=False)  # Price per unit for bulk supply
    min_order_quantity = db.Column(db.Integer, nullable=False, default=10)
    preparation_hours = db.Column(db.Integer, nullable=False, default=24)  # Hours needed to prepare item
    food_type = db.Column(db.String(10), nullable=False, default='veg')  # 'veg' or 'non-veg'
    description = db.Column(db.Text, nullable=True)
    availability_status = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    vendor = db.relationship('User', backref='vendor_items', foreign_keys=[vendor_id])
    provider_selections = db.relationship('ProviderVendorItem', backref='vendor_item', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<VendorItem {self.name} - ₹{self.bulk_price}/unit>'
    
    @property
    def formatted_bulk_price(self):
        """Return formatted bulk price"""
        return f"₹{self.bulk_price:.2f}"
    
    @property
    def is_available(self):
        """Check if item is available"""
        return self.availability_status
    
    def to_dict(self):
        """Convert vendor item to dictionary"""
        return {
            'item_id': self.item_id,
            'vendor_id': self.vendor_id,
            'name': self.name,
            'image_url': self.image_url,
            'bulk_price': self.bulk_price,
            'min_order_quantity': self.min_order_quantity,
            'description': self.description,
            'availability_status': self.availability_status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }