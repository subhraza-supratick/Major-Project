from app import create_app
from models import db
from models.vendor_item import VendorItem

app = create_app('development')
app.app_context().push()

items = VendorItem.query.all()
print(f'Total items in DB: {len(items)}')
for item in items:
    print(f'{item.name} - vendor_id={item.vendor_id}, food_type={item.food_type}')
