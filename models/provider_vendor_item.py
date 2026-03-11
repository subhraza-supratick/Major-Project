from datetime import datetime
from models import db


class ProviderVendorItem(db.Model):
    """Provider-Vendor Item mapping for providers selecting vendor items"""
    
    __tablename__ = 'provider_vendor_items'
    
    mapping_id = db.Column(db.Integer, primary_key=True)
    provider_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False, index=True)
    vendor_item_id = db.Column(db.Integer, db.ForeignKey('vendor_items.item_id'), nullable=False, index=True)
    retail_price = db.Column(db.Float, nullable=False)  # Price provider charges to employees
    quantity_ordered = db.Column(db.Integer, nullable=False, default=0)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    provider = db.relationship('User', backref='selected_vendor_items', foreign_keys=[provider_id])
    
    def __repr__(self):
        return f'<ProviderVendorItem Provider:{self.provider_id} VendorItem:{self.vendor_item_id}>'
    
    @property
    def formatted_retail_price(self):
        """Return formatted retail price"""
        return f"₹{self.retail_price:.2f}"
    
    @property
    def profit_margin(self):
        """Calculate profit margin"""
        if self.vendor_item:
            return self.retail_price - self.vendor_item.bulk_price
        return 0.0
    
    @property
    def profit_percentage(self):
        """Calculate profit percentage"""
        if self.vendor_item and self.vendor_item.bulk_price > 0:
            return ((self.retail_price - self.vendor_item.bulk_price) / self.vendor_item.bulk_price) * 100
        return 0.0
    
    def to_dict(self):
        """Convert mapping to dictionary"""
        return {
            'mapping_id': self.mapping_id,
            'provider_id': self.provider_id,
            'vendor_item_id': self.vendor_item_id,
            'retail_price': self.retail_price,
            'quantity_ordered': self.quantity_ordered,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }