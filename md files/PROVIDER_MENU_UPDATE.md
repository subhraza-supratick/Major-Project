# Provider Menu Management Update

## Overview
Updated the provider menu management system to allow providers to:
1. View items from delivered vendor orders
2. Add vendor items to their menu with custom pricing
3. Add their own custom food items with photos
4. See employee orders in the orders section

## Changes Made

### 1. Database Schema Updates
**File**: `scripts/update_menu_item_model.py`
- Added migration script to update menu_items table
- New columns:
  - `source_type`: VARCHAR(20) - 'vendor' or 'custom'
  - `vendor_item_id`: INTEGER - reference to vendor_items table
  - `food_type`: VARCHAR(10) - 'veg' or 'non-veg'

### 2. Model Updates
**File**: `models/menu_item.py`
- Added `source_type` field to track if item is from vendor or custom
- Added `vendor_item_id` foreign key to link to vendor items
- Added `food_type` field for veg/non-veg classification
- Added relationship to VendorItem model

### 3. New Routes
**File**: `routes/provider.py`

#### `/provider/my-vendor-items`
- Shows all items from delivered vendor orders
- Displays which items are already in menu
- Allows adding vendor items to menu with custom retail price

#### `/provider/add-vendor-item-to-menu/<item_id>`
- POST route to add vendor item to provider's menu
- Takes retail_price and category as parameters
- Creates MenuItem with source_type='vendor'

#### `/provider/add-custom-item`
- GET/POST route for adding custom menu items
- Handles image upload for food photos
- Allows setting veg/non-veg type
- Creates MenuItem with source_type='custom'

### 4. New Templates

#### `templates/provider/my_vendor_items.html`
- Grid layout showing vendor items from delivered orders
- Each card shows:
  - Food image
  - Name and description
  - Veg/Non-veg badge
  - Bulk price and quantity ordered
  - Vendor name
  - Form to add to menu (if not already added)
  - Retail price input with suggested markup
  - Category selector
- Shows "Already in menu" status for added items

#### `templates/provider/add_custom_item.html`
- Form to add custom menu items
- Fields:
  - Item name
  - Category dropdown
  - Price
  - Food type (veg/non-veg)
  - Description
  - Image upload
  - Availability status

### 5. Updated Templates

#### `templates/base.html`
- Updated provider sidebar menu:
  - Added "My Items" link to view vendor items
  - Added "Menu" link to manage menu
  - Reorganized menu structure

#### `templates/provider/manage_menu.html`
- Added "Type" column showing veg/non-veg badge
- Added "Source" column showing vendor/custom badge
- Removed description column for cleaner layout
- Updated table headers

### 6. Features

#### For Providers:
1. **View Vendor Items**: See all items from delivered vendor orders
2. **Add to Menu**: Add vendor items with custom pricing (suggested 50% markup)
3. **Custom Items**: Add own food items with photos
4. **Menu Management**: View all menu items with source tracking
5. **Order Management**: Existing orders section shows employee orders

#### Employee Experience:
- Employees see all menu items (both vendor-sourced and custom)
- Each item shows veg/non-veg indicator
- Food photos displayed when available
- Can order from provider's complete menu

## How It Works

### Workflow:
1. **Provider orders from vendor** → Creates VendorOrder
2. **Vendor delivers order** → VendorOrder status = 'Delivered'
3. **Provider views "My Items"** → Shows delivered vendor items
4. **Provider adds to menu** → Creates MenuItem with:
   - source_type = 'vendor'
   - vendor_item_id = reference to vendor item
   - Custom retail price
   - All vendor item details (name, image, food_type, description)
5. **Provider can also add custom items** → Creates MenuItem with:
   - source_type = 'custom'
   - Custom details and photo upload
6. **Employees order** → Order from provider's complete menu
7. **Provider manages orders** → Existing orders section

## Running the Migration

```bash
# Run the migration script
python scripts/update_menu_item_model.py
```

## Benefits

1. **Flexibility**: Providers can source from vendors AND add own items
2. **Profit Control**: Set custom retail prices for vendor items
3. **Visual Appeal**: Food photos for better employee experience
4. **Transparency**: Track which items are from vendors vs custom
5. **Dietary Info**: Veg/non-veg indicators for all items
6. **Inventory Tracking**: Know which items came from which vendor

## Next Steps (Optional Enhancements)

1. Add stock quantity tracking for vendor items
2. Auto-reorder when stock is low
3. Bulk edit pricing for multiple items
4. Analytics on vendor vs custom item sales
5. Employee ratings for menu items
