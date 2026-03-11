from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import current_user
from models import db
from models.menu_item import MenuItem
from models.order import Order
from models.order_detail import OrderDetail
from models.user import User
from forms.menu_forms import MenuItemForm
from forms.order_forms import OrderStatusForm
from utils.decorators import provider_only
from datetime import datetime, timedelta
from sqlalchemy import func

provider_bp = Blueprint('provider', __name__, url_prefix='/provider')


@provider_bp.route('/dashboard')
@provider_only
def dashboard():
    """Provider dashboard - overview of orders and menu items"""
    # Get today's date
    today = datetime.now().date()
    
    # Get statistics
    total_menu_items = MenuItem.query.filter_by(provider_id=current_user.user_id).count()
    
    active_orders = Order.query.filter_by(provider_id=current_user.user_id)\
                               .filter(Order.order_status.in_(['Pending', 'Preparing', 'Ready']))\
                               .count()
    
    today_orders = Order.query.filter_by(provider_id=current_user.user_id)\
                              .filter(func.date(Order.created_at) == today)\
                              .count()
    
    today_revenue = db.session.query(func.sum(Order.total_amount))\
                             .filter_by(provider_id=current_user.user_id)\
                             .filter(func.date(Order.created_at) == today)\
                             .scalar() or 0.0
    
    # Get pending orders
    pending_orders = Order.query.filter_by(provider_id=current_user.user_id, order_status='Pending')\
                                .order_by(Order.created_at.asc())\
                                .limit(5).all()
    
    # Get preparing orders
    preparing_orders = Order.query.filter_by(provider_id=current_user.user_id, order_status='Preparing')\
                                  .order_by(Order.created_at.asc())\
                                  .limit(5).all()
    
    # Get ready orders
    ready_orders = Order.query.filter_by(provider_id=current_user.user_id, order_status='Ready')\
                              .order_by(Order.created_at.asc())\
                              .limit(5).all()
    
    # ML Insights
    from ml.ml_manager import ml_manager
    demand_forecast = None
    popular_items = None
    pricing_insights = None
    anomalies = None
    
    try:
        demand_forecast = ml_manager.predict_demand(db, current_user.user_id, days_ahead=7)
        popular_items = ml_manager.predict_popular_items(db, current_user.user_id, None, top_n=5)
        pricing_insights = ml_manager.get_pricing_insights(db, current_user.user_id)
        anomalies = ml_manager.get_provider_anomalies(db, current_user.user_id, lookback_days=7)
    except Exception as e:
        print(f"ML insights error: {e}")
    
    return render_template('provider/dashboard.html',
                         total_menu_items=total_menu_items,
                         active_orders=active_orders,
                         today_orders=today_orders,
                         today_revenue=today_revenue,
                         pending_orders=pending_orders,
                         preparing_orders=preparing_orders,
                         ready_orders=ready_orders,
                         demand_forecast=demand_forecast,
                         popular_items=popular_items,
                         pricing_insights=pricing_insights,
                         anomalies=anomalies)


@provider_bp.route('/orders')
@provider_only
def orders():
    """View all orders with filters"""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    date_filter = request.args.get('date', '')
    
    # Build query
    query = Order.query.filter_by(provider_id=current_user.user_id)
    
    # Apply status filter
    if status_filter:
        query = query.filter_by(order_status=status_filter)
    
    # Apply date filter
    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
            query = query.filter(func.date(Order.created_at) == filter_date)
        except ValueError:
            flash('Invalid date format.', 'warning')
    
    # Paginate results
    pagination = query.order_by(Order.created_at.desc()).paginate(
        page=page, per_page=15, error_out=False
    )
    
    orders = pagination.items
    
    # Get order statuses for filter
    statuses = ['Pending', 'Preparing', 'Ready', 'Completed', 'Cancelled']
    
    return render_template('provider/orders.html',
                         orders=orders,
                         pagination=pagination,
                         statuses=statuses,
                         current_status=status_filter,
                         current_date=date_filter)


@provider_bp.route('/update-order-status/<int:order_id>', methods=['POST'])
@provider_only
def update_order_status(order_id):
    """Update order status"""
    order = Order.query.get_or_404(order_id)
    
    # Verify order belongs to current provider
    if order.provider_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('provider.orders'))
    
    # Additional security: verify the order is from a user of the same company
    if order.customer.company_name != current_user.company_name:
        flash('Access denied - invalid order.', 'danger')
        return redirect(url_for('provider.orders'))
    
    new_status = request.form.get('status')
    
    # Validate status
    valid_statuses = ['Pending', 'Preparing', 'Ready', 'Completed']
    if new_status not in valid_statuses:
        flash('Invalid order status.', 'danger')
        return redirect(url_for('provider.orders'))
    
    # Don't allow updating cancelled orders
    if order.order_status == 'Cancelled':
        flash('Cannot update a cancelled order.', 'warning')
        return redirect(url_for('provider.orders'))
    
    try:
        order.order_status = new_status
        order.updated_at = datetime.utcnow()
        db.session.commit()
        flash(f'Order {order.token_number} status updated to {new_status}.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while updating order status.', 'danger')
        print(f"Update order status error: {e}")
    
    # Redirect back to referring page or orders page
    return redirect(request.referrer or url_for('provider.orders'))


@provider_bp.route('/manage-menu')
@provider_only
def manage_menu():
    """View and manage all menu items"""
    page = request.args.get('page', 1, type=int)
    category_filter = request.args.get('category', '')
    availability_filter = request.args.get('availability', '')
    
    # Build query
    query = MenuItem.query.filter_by(provider_id=current_user.user_id)
    
    # Apply filters
    if category_filter:
        query = query.filter_by(category=category_filter)
    
    if availability_filter:
        is_available = availability_filter == 'available'
        query = query.filter_by(availability_status=is_available)
    
    # Paginate results
    pagination = query.order_by(MenuItem.category, MenuItem.name).paginate(
        page=page, per_page=15, error_out=False
    )
    
    menu_items = pagination.items
    
    # Get categories
    categories = ['Breakfast', 'Lunch', 'Snacks', 'Beverages', 'Desserts']
    
    return render_template('provider/manage_menu.html',
                         menu_items=menu_items,
                         pagination=pagination,
                         categories=categories,
                         current_category=category_filter,
                         current_availability=availability_filter)


@provider_bp.route('/add-item', methods=['GET', 'POST'])
@provider_only
def add_item():
    """Add new menu item"""
    form = MenuItemForm()
    
    if form.validate_on_submit():
        try:
            menu_item = MenuItem(
                provider_id=current_user.user_id,
                name=form.name.data.strip(),
                category=form.category.data,
                price=round(form.price.data, 2),
                description=form.description.data.strip() if form.description.data else None,
                availability_status=form.availability_status.data
            )
            
            db.session.add(menu_item)
            db.session.commit()
            
            flash(f'{menu_item.name} added to menu successfully!', 'success')
            return redirect(url_for('provider.manage_menu'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while adding the menu item.', 'danger')
            print(f"Add item error: {e}")
    
    return render_template('provider/add_item.html', form=form)


@provider_bp.route('/edit-item/<int:item_id>', methods=['GET', 'POST'])
@provider_only
def edit_item(item_id):
    """Edit existing menu item"""
    menu_item = MenuItem.query.get_or_404(item_id)
    
    # Verify item belongs to current provider
    if menu_item.provider_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('provider.manage_menu'))
    
    form = MenuItemForm(obj=menu_item)
    
    if form.validate_on_submit():
        try:
            menu_item.name = form.name.data.strip()
            menu_item.category = form.category.data
            menu_item.price = round(form.price.data, 2)
            menu_item.description = form.description.data.strip() if form.description.data else None
            menu_item.availability_status = form.availability_status.data
            menu_item.updated_at = datetime.utcnow()
            
            db.session.commit()
            
            flash(f'{menu_item.name} updated successfully!', 'success')
            return redirect(url_for('provider.manage_menu'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating the menu item.', 'danger')
            print(f"Edit item error: {e}")
    
    return render_template('provider/edit_item.html', form=form, menu_item=menu_item)


@provider_bp.route('/delete-item/<int:item_id>', methods=['POST'])
@provider_only
def delete_item(item_id):
    """Delete menu item"""
    menu_item = MenuItem.query.get_or_404(item_id)
    
    # Verify item belongs to current provider
    if menu_item.provider_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('provider.manage_menu'))
    
    # Check if item has any pending orders
    pending_orders = db.session.query(OrderDetail)\
                               .join(Order)\
                               .filter(OrderDetail.item_id == item_id)\
                               .filter(Order.order_status.in_(['Pending', 'Preparing']))\
                               .count()
    
    if pending_orders > 0:
        flash('Cannot delete item with pending orders. Mark it as unavailable instead.', 'warning')
        return redirect(url_for('provider.manage_menu'))
    
    try:
        item_name = menu_item.name
        db.session.delete(menu_item)
        db.session.commit()
        flash(f'{item_name} deleted successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while deleting the menu item.', 'danger')
        print(f"Delete item error: {e}")
    
    return redirect(url_for('provider.manage_menu'))


@provider_bp.route('/toggle-availability/<int:item_id>', methods=['POST'])
@provider_only
def toggle_availability(item_id):
    """Toggle menu item availability"""
    menu_item = MenuItem.query.get_or_404(item_id)
    
    # Verify item belongs to current provider
    if menu_item.provider_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('provider.manage_menu'))
    
    try:
        menu_item.availability_status = not menu_item.availability_status
        menu_item.updated_at = datetime.utcnow()
        db.session.commit()
        
        status = "available" if menu_item.availability_status else "unavailable"
        flash(f'{menu_item.name} marked as {status}.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while updating availability.', 'danger')
        print(f"Toggle availability error: {e}")
    
    return redirect(url_for('provider.manage_menu'))


@provider_bp.route('/select-vendors')
@provider_only
def select_vendors():
    """Browse available vendors in same city"""
    from models.vendor_item import VendorItem
    
    # Get vendors from same city
    vendors = User.query.filter_by(
        role='vendor',
        city=current_user.city,
        is_active=True
    ).all()
    
    # Get item count for each vendor
    vendor_data = []
    for vendor in vendors:
        item_count = VendorItem.query.filter_by(
            vendor_id=vendor.user_id,
            availability_status=True
        ).count()
        vendor_data.append({
            'vendor': vendor,
            'item_count': item_count
        })
    
    return render_template('provider/select_vendors.html',
                         vendor_data=vendor_data)


@provider_bp.route('/vendor-items/<int:vendor_id>')
@provider_only
def vendor_items(vendor_id):
    """View items from a specific vendor"""
    from models.vendor_item import VendorItem
    
    vendor = User.query.get_or_404(vendor_id)
    
    # Verify vendor is from same city
    if vendor.city != current_user.city or vendor.role != 'vendor':
        flash('Invalid vendor.', 'danger')
        return redirect(url_for('provider.select_vendors'))
    
    page = request.args.get('page', 1, type=int)
    food_type_filter = request.args.get('food_type', '')
    
    # Build query
    query = VendorItem.query.filter_by(
        vendor_id=vendor_id,
        availability_status=True
    )
    
    # Apply food type filter
    if food_type_filter:
        query = query.filter_by(food_type=food_type_filter)
    
    # Paginate
    pagination = query.order_by(VendorItem.name).paginate(
        page=page, per_page=12, error_out=False
    )
    
    vendor_items = pagination.items
    
    return render_template('provider/vendor_items.html',
                         vendor=vendor,
                         vendor_items=vendor_items,
                         pagination=pagination,
                         current_food_type=food_type_filter,
                         now=datetime.now(),
                         timedelta=timedelta)


@provider_bp.route('/add-to-vendor-cart', methods=['POST'])
@provider_only
def add_to_vendor_cart():
    """Add item to cart and redirect to checkout"""
    from flask import session
    from models.vendor_item import VendorItem
    
    item_id = int(request.form.get('item_id'))
    vendor_id = int(request.form.get('vendor_id'))
    quantity = int(request.form.get('quantity'))
    delivery_date_str = request.form.get('delivery_date')
    delivery_time_slot = request.form.get('delivery_time_slot')
    
    vendor_item = VendorItem.query.get_or_404(item_id)
    
    # Validate
    if quantity < vendor_item.min_order_quantity:
        flash(f'Minimum order quantity is {vendor_item.min_order_quantity} units.', 'warning')
        return redirect(url_for('provider.vendor_items', vendor_id=vendor_id))
    
    # Store in session
    session['vendor_cart'] = {
        'item_id': item_id,
        'vendor_id': vendor_id,
        'quantity': quantity,
        'delivery_date': delivery_date_str,
        'delivery_time_slot': delivery_time_slot
    }
    
    return redirect(url_for('provider.vendor_checkout'))


@provider_bp.route('/vendor-checkout')
@provider_only
def vendor_checkout():
    """Checkout page for vendor order"""
    from flask import session
    from models.vendor_item import VendorItem
    from utils.upi_qr import generate_upi_qr
    
    cart = session.get('vendor_cart')
    if not cart:
        flash('No items in cart.', 'warning')
        return redirect(url_for('provider.select_vendors'))
    
    vendor_item = VendorItem.query.get_or_404(cart['item_id'])
    vendor = vendor_item.vendor
    
    # Calculate totals
    subtotal = vendor_item.bulk_price * cart['quantity']
    tax = subtotal * 0.05  # 5% tax
    total = subtotal + tax
    
    delivery_date = datetime.strptime(cart['delivery_date'], '%Y-%m-%d').date()
    
    # Generate UPI QR code if vendor has UPI ID
    upi_qr_code = None
    if vendor.upi_id:
        try:
            upi_qr_code = generate_upi_qr(
                upi_id=vendor.upi_id,
                amount=total,
                payee_name=vendor.name,
                transaction_note=f"Order from {current_user.name}"
            )
        except Exception as e:
            print(f"Error generating UPI QR: {e}")
    
    return render_template('provider/vendor_checkout.html',
                         vendor_item=vendor_item,
                         vendor=vendor,
                         cart=cart,
                         subtotal=subtotal,
                         tax=tax,
                         total=total,
                         delivery_date=delivery_date,
                         provider=current_user,
                         upi_qr_code=upi_qr_code,
                         datetime=datetime)


@provider_bp.route('/confirm-vendor-order', methods=['POST'])
@provider_only
def confirm_vendor_order():
    """Confirm and place vendor order"""
    from flask import session
    from models.vendor_item import VendorItem
    from models.vendor_order import VendorOrder
    from werkzeug.utils import secure_filename
    import os
    
    cart = session.get('vendor_cart')
    if not cart:
        flash('No items in cart.', 'warning')
        return redirect(url_for('provider.select_vendors'))
    
    vendor_item = VendorItem.query.get_or_404(cart['item_id'])
    
    # Get payment verification data
    transaction_id = request.form.get('transaction_id', '').strip()
    payment_screenshot = request.files.get('payment_screenshot')
    
    if not transaction_id or not payment_screenshot:
        flash('Transaction ID and payment screenshot are required.', 'danger')
        return redirect(url_for('provider.vendor_checkout'))
    
    try:
        delivery_date = datetime.strptime(cart['delivery_date'], '%Y-%m-%d').date()
        
        # Calculate total
        subtotal = vendor_item.bulk_price * cart['quantity']
        tax = subtotal * 0.05
        total_amount = subtotal + tax
        
        # Handle screenshot upload
        screenshot_path = None
        if payment_screenshot and payment_screenshot.filename:
            filename = secure_filename(payment_screenshot.filename)
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            filename = f"payment_{timestamp}_{filename}"
            upload_folder = 'static/uploads/payment_proofs'
            os.makedirs(upload_folder, exist_ok=True)
            payment_screenshot.save(os.path.join(upload_folder, filename))
            screenshot_path = f"static/uploads/payment_proofs/{filename}"
        
        # Create vendor order with Pending status (awaiting verification)
        vendor_order = VendorOrder(
            provider_id=current_user.user_id,
            vendor_id=cart['vendor_id'],
            vendor_item_id=cart['item_id'],
            quantity=cart['quantity'],
            unit_price=vendor_item.bulk_price,
            total_amount=total_amount,
            order_status='Pending',
            transaction_id=transaction_id,
            payment_screenshot=screenshot_path,
            delivery_date=delivery_date,
            delivery_time_slot=cart['delivery_time_slot']
        )
        
        db.session.add(vendor_order)
        db.session.commit()
        
        # Clear cart
        session.pop('vendor_cart', None)
        
        flash('Order placed! Vendor will verify your payment and confirm the order.', 'success')
        return redirect(url_for('provider.my_vendor_orders'))
        
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while placing the order.', 'danger')
        print(f"Confirm vendor order error: {e}")
        return redirect(url_for('provider.vendor_checkout'))


@provider_bp.route('/cancel-vendor-checkout')
@provider_only
def cancel_vendor_checkout():
    """Cancel checkout and clear cart"""
    from flask import session
    cart = session.get('vendor_cart')
    if cart:
        vendor_id = cart.get('vendor_id')
        session.pop('vendor_cart', None)
        return redirect(url_for('provider.vendor_items', vendor_id=vendor_id))
    return redirect(url_for('provider.select_vendors'))


@provider_bp.route('/select-vendor-item/<int:item_id>', methods=['POST'])
@provider_only
def select_vendor_item(item_id):
    """Order bulk item from vendor"""
    from models.vendor_item import VendorItem
    from models.vendor_order import VendorOrder
    
    vendor_item = VendorItem.query.get_or_404(item_id)
    
    # Check if vendor is from same city
    if vendor_item.vendor.city != current_user.city:
        flash('You can only order from vendors in your city.', 'danger')
        return redirect(url_for('provider.vendor_items', vendor_id=vendor_item.vendor_id))
    
    # Get form data
    quantity = int(request.form.get('quantity'))
    delivery_date_str = request.form.get('delivery_date')
    delivery_time_slot = request.form.get('delivery_time_slot')
    
    # Validate minimum order quantity
    if quantity < vendor_item.min_order_quantity:
        flash(f'Minimum order quantity is {vendor_item.min_order_quantity} units.', 'warning')
        return redirect(url_for('provider.vendor_items', vendor_id=vendor_item.vendor_id))
    
    # Validate delivery date and time
    if not delivery_date_str or not delivery_time_slot:
        flash('Please select delivery date and time slot.', 'warning')
        return redirect(url_for('provider.vendor_items', vendor_id=vendor_item.vendor_id))
    
    try:
        delivery_date = datetime.strptime(delivery_date_str, '%Y-%m-%d').date()
        
        # Validate delivery date is after preparation time
        min_delivery = datetime.now() + timedelta(hours=vendor_item.preparation_hours)
        if datetime.combine(delivery_date, datetime.min.time()) < min_delivery.replace(hour=0, minute=0, second=0, microsecond=0):
            flash(f'Delivery date must be at least {vendor_item.preparation_hours} hours from now.', 'warning')
            return redirect(url_for('provider.vendor_items', vendor_id=vendor_item.vendor_id))
        
        # Calculate total
        total_amount = vendor_item.bulk_price * quantity
        
        # Create vendor order
        vendor_order = VendorOrder(
            provider_id=current_user.user_id,
            vendor_id=vendor_item.vendor_id,
            vendor_item_id=item_id,
            quantity=quantity,
            unit_price=vendor_item.bulk_price,
            total_amount=total_amount,
            order_status='Pending',
            delivery_date=delivery_date,
            delivery_time_slot=delivery_time_slot
        )
        
        db.session.add(vendor_order)
        db.session.commit()
        
        flash(f'Order placed! {vendor_item.name} x{quantity} will be delivered on {delivery_date.strftime("%d %b %Y")} at {delivery_time_slot}.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while placing the order.', 'danger')
        print(f"Order vendor item error: {e}")
    
    return redirect(url_for('provider.my_vendor_orders'))


@provider_bp.route('/my-vendor-orders')
@provider_only
def my_vendor_orders():
    """View provider's bulk orders from vendors"""
    from models.vendor_order import VendorOrder
    
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    
    # Get provider's orders
    query = VendorOrder.query.filter_by(provider_id=current_user.user_id)
    
    # Apply status filter
    if status_filter:
        query = query.filter_by(order_status=status_filter)
    
    pagination = query.order_by(VendorOrder.created_at.desc()).paginate(
        page=page, per_page=15, error_out=False
    )
    
    vendor_orders = pagination.items
    
    # Get statuses
    statuses = ['Pending', 'Confirmed', 'Delivered', 'Cancelled']
    
    return render_template('provider/my_vendor_orders.html',
                         vendor_orders=vendor_orders,
                         pagination=pagination,
                         statuses=statuses,
                         current_status=status_filter)


@provider_bp.route('/cancel-vendor-order/<int:order_id>', methods=['POST'])
@provider_only
def cancel_vendor_order(order_id):
    """Cancel a vendor order"""
    from models.vendor_order import VendorOrder
    
    vendor_order = VendorOrder.query.get_or_404(order_id)
    
    # Verify order belongs to current provider
    if vendor_order.provider_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('provider.my_vendor_orders'))
    
    # Can only cancel pending orders
    if vendor_order.order_status != 'Pending':
        flash('Can only cancel pending orders.', 'warning')
        return redirect(url_for('provider.my_vendor_orders'))
    
    try:
        vendor_order.order_status = 'Cancelled'
        vendor_order.updated_at = datetime.utcnow()
        db.session.commit()
        flash('Order cancelled successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while cancelling the order.', 'danger')
        print(f"Cancel vendor order error: {e}")
    
    return redirect(url_for('provider.my_vendor_orders'))


@provider_bp.route('/reports')
@provider_only
def reports():
    """View basic reports and statistics"""
    # Date range for reports (last 30 days)
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=30)
    
    # Total orders in date range
    total_orders = Order.query.filter_by(provider_id=current_user.user_id)\
                              .filter(func.date(Order.created_at) >= start_date)\
                              .filter(func.date(Order.created_at) <= end_date)\
                              .count()
    
    # Total revenue in date range
    total_revenue = db.session.query(func.sum(Order.total_amount))\
                             .filter_by(provider_id=current_user.user_id)\
                             .filter(Order.order_status != 'Cancelled')\
                             .filter(func.date(Order.created_at) >= start_date)\
                             .filter(func.date(Order.created_at) <= end_date)\
                             .scalar() or 0.0
    
    # Orders by status
    orders_by_status = db.session.query(Order.order_status, func.count(Order.order_id))\
                                 .filter_by(provider_id=current_user.user_id)\
                                 .filter(func.date(Order.created_at) >= start_date)\
                                 .filter(func.date(Order.created_at) <= end_date)\
                                 .group_by(Order.order_status)\
                                 .all()
    
    # Top selling items
    top_items = db.session.query(
                    MenuItem.name,
                    func.sum(OrderDetail.quantity).label('total_quantity'),
                    func.sum(OrderDetail.subtotal).label('total_revenue')
                )\
                .join(OrderDetail)\
                .join(Order)\
                .filter(MenuItem.provider_id == current_user.user_id)\
                .filter(Order.order_status != 'Cancelled')\
                .filter(func.date(Order.created_at) >= start_date)\
                .filter(func.date(Order.created_at) <= end_date)\
                .group_by(MenuItem.name)\
                .order_by(func.sum(OrderDetail.quantity).desc())\
                .limit(10)\
                .all()
    
    # Recent completed orders
    recent_completed = Order.query.filter_by(provider_id=current_user.user_id, order_status='Completed')\
                                  .order_by(Order.updated_at.desc())\
                                  .limit(10).all()
    
    return render_template('provider/reports.html',
                         total_orders=total_orders,
                         total_revenue=total_revenue,
                         orders_by_status=orders_by_status,
                         top_items=top_items,
                         recent_completed=recent_completed,
                         start_date=start_date,
                         end_date=end_date)


@provider_bp.route('/profile', methods=['GET', 'POST'])
@provider_only
def profile():
    """Update provider profile"""
    if request.method == 'POST':
        try:
            # Handle profile picture upload
            if 'profile_picture' in request.files:
                image = request.files['profile_picture']
                if image and image.filename:
                    from werkzeug.utils import secure_filename
                    import os
                    filename = secure_filename(image.filename)
                    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
                    filename = f"{timestamp}_{filename}"
                    upload_folder = 'static/uploads/profiles'
                    os.makedirs(upload_folder, exist_ok=True)
                    image.save(os.path.join(upload_folder, filename))
                    current_user.profile_picture = f"static/uploads/profiles/{filename}"
            
            # Update other fields
            current_user.name = request.form.get('name').strip()
            current_user.state = request.form.get('state')
            current_user.city = request.form.get('city')
            
            db.session.commit()
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('provider.profile'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating your profile.', 'danger')
            print(f"Profile update error: {e}")
    
    from utils.location_data import get_all_states, get_cities_by_state
    states = get_all_states()
    cities = get_cities_by_state(current_user.state) if current_user.state else []
    
    return render_template('provider/profile.html', states=states, cities=cities)


@provider_bp.route('/my-vendor-items')
@provider_only
def my_vendor_items():
    """View items from delivered vendor orders"""
    from models.vendor_order import VendorOrder
    from models.vendor_item import VendorItem
    
    # Get delivered vendor orders
    delivered_orders = VendorOrder.query.filter_by(
        provider_id=current_user.user_id,
        order_status='Delivered'
    ).all()
    
    # Get unique vendor items from delivered orders
    vendor_items_data = []
    for order in delivered_orders:
        vendor_item = order.vendor_item
        if vendor_item:
            # Check if already added to menu
            existing_menu_item = MenuItem.query.filter_by(
                provider_id=current_user.user_id,
                vendor_item_id=vendor_item.item_id
            ).first()
            
            vendor_items_data.append({
                'vendor_item': vendor_item,
                'order': order,
                'in_menu': existing_menu_item is not None,
                'menu_item': existing_menu_item
            })
    
    return render_template('provider/my_vendor_items.html',
                         vendor_items_data=vendor_items_data)


@provider_bp.route('/add-vendor-item-to-menu/<int:vendor_item_id>', methods=['POST'])
@provider_only
def add_vendor_item_to_menu(vendor_item_id):
    """Add vendor item to provider's menu"""
    from models.vendor_item import VendorItem
    from werkzeug.utils import secure_filename
    import os
    
    vendor_item = VendorItem.query.get_or_404(vendor_item_id)
    
    # Check if already in menu
    existing = MenuItem.query.filter_by(
        provider_id=current_user.user_id,
        vendor_item_id=vendor_item_id
    ).first()
    
    if existing:
        flash('This item is already in your menu.', 'warning')
        return redirect(url_for('provider.my_vendor_items'))
    
    try:
        retail_price = float(request.form.get('retail_price'))
        category = request.form.get('category')
        
        # Create menu item from vendor item
        menu_item = MenuItem(
            provider_id=current_user.user_id,
            name=vendor_item.name,
            category=category,
            price=retail_price,
            description=vendor_item.description,
            availability_status=True,
            image_url=vendor_item.image_url,
            source_type='vendor',
            vendor_item_id=vendor_item_id,
            food_type=vendor_item.food_type
        )
        
        db.session.add(menu_item)
        db.session.commit()
        
        flash(f'{vendor_item.name} added to your menu successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while adding item to menu.', 'danger')
        print(f"Add vendor item to menu error: {e}")
    
    return redirect(url_for('provider.my_vendor_items'))


@provider_bp.route('/add-custom-item', methods=['GET', 'POST'])
@provider_only
def add_custom_item():
    """Add custom menu item (not from vendor)"""
    if request.method == 'POST':
        try:
            from werkzeug.utils import secure_filename
            import os
            
            name = request.form.get('name').strip()
            category = request.form.get('category')
            price = float(request.form.get('price'))
            description = request.form.get('description', '').strip()
            food_type = request.form.get('food_type')
            availability_status = request.form.get('availability_status') == 'True'
            
            # Handle image upload
            image_url = None
            if 'image' in request.files:
                image = request.files['image']
                if image and image.filename:
                    filename = secure_filename(image.filename)
                    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
                    filename = f"{timestamp}_{filename}"
                    upload_folder = 'static/uploads/menu_items'
                    os.makedirs(upload_folder, exist_ok=True)
                    image.save(os.path.join(upload_folder, filename))
                    image_url = f"static/uploads/menu_items/{filename}"
            
            menu_item = MenuItem(
                provider_id=current_user.user_id,
                name=name,
                category=category,
                price=price,
                description=description if description else None,
                availability_status=availability_status,
                image_url=image_url,
                source_type='custom',
                food_type=food_type
            )
            
            db.session.add(menu_item)
            db.session.commit()
            
            flash(f'{name} added to menu successfully!', 'success')
            return redirect(url_for('provider.manage_menu'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while adding the menu item.', 'danger')
            print(f"Add custom item error: {e}")
    
    categories = ['Breakfast', 'Lunch', 'Snacks', 'Beverages', 'Desserts']
    return render_template('provider/add_custom_item.html', categories=categories)