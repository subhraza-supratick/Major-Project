from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import current_user
from models import db
from models.vendor_item import VendorItem
from models.provider_vendor_item import ProviderVendorItem
from models.user import User
from utils.decorators import vendor_only
from datetime import datetime, timedelta
from sqlalchemy import func

vendor_bp = Blueprint('vendor', __name__, url_prefix='/vendor')


@vendor_bp.route('/dashboard')
@vendor_only
def dashboard():
    """Vendor dashboard - overview of items and orders"""
    from models.vendor_order import VendorOrder
    
    # Get statistics
    total_items = VendorItem.query.filter_by(vendor_id=current_user.user_id).count()
    
    active_items = VendorItem.query.filter_by(
        vendor_id=current_user.user_id, 
        availability_status=True
    ).count()
    
    # Total orders from providers
    total_orders = VendorOrder.query.filter_by(vendor_id=current_user.user_id).count()
    
    # Active providers (unique providers who ordered)
    active_providers = db.session.query(VendorOrder.provider_id)\
                                 .filter(VendorOrder.vendor_id == current_user.user_id)\
                                 .distinct().count()
    
    # Get active orders (Pending and Confirmed)
    active_orders = VendorOrder.query.filter_by(vendor_id=current_user.user_id)\
                                    .filter(VendorOrder.order_status.in_(['Pending', 'Confirmed']))\
                                    .order_by(VendorOrder.created_at.asc())\
                                    .all()
    
    # Get top selling items from last 7 days
    seven_days_ago = datetime.now() - timedelta(days=7)
    top_items = db.session.query(
                    VendorItem.name,
                    VendorItem.image_url,
                    func.sum(VendorOrder.quantity).label('total_ordered'),
                    func.count(VendorOrder.order_id).label('order_count')
                )\
                .join(VendorOrder)\
                .filter(VendorItem.vendor_id == current_user.user_id)\
                .filter(VendorOrder.created_at >= seven_days_ago)\
                .group_by(VendorItem.item_id)\
                .order_by(func.sum(VendorOrder.quantity).desc())\
                .limit(5).all()
    
    return render_template('vendor/dashboard.html',
                         total_items=total_items,
                         active_items=active_items,
                         total_orders=total_orders,
                         active_providers=active_providers,
                         active_orders=active_orders,
                         top_items=top_items)


@vendor_bp.route('/manage-items')
@vendor_only
def manage_items():
    """View and manage all vendor items"""
    page = request.args.get('page', 1, type=int)
    availability_filter = request.args.get('availability', '')
    food_type_filter = request.args.get('food_type', '')
    
    # Build query
    query = VendorItem.query.filter_by(vendor_id=current_user.user_id)
    
    # Apply filters
    if availability_filter:
        is_available = availability_filter == 'available'
        query = query.filter_by(availability_status=is_available)
    
    if food_type_filter:
        query = query.filter_by(food_type=food_type_filter)
    
    # Order by food_type first (veg first), then by name
    pagination = query.order_by(VendorItem.food_type, VendorItem.name).paginate(
        page=page, per_page=15, error_out=False
    )
    
    vendor_items = pagination.items
    
    return render_template('vendor/manage_items.html',
                         vendor_items=vendor_items,
                         pagination=pagination,
                         current_availability=availability_filter,
                         current_food_type=food_type_filter)


@vendor_bp.route('/add-item', methods=['GET', 'POST'])
@vendor_only
def add_item():
    """Add new vendor item"""
    if request.method == 'POST':
        try:
            # Handle image upload
            image_url = None
            if 'image' in request.files:
                image = request.files['image']
                if image and image.filename:
                    from werkzeug.utils import secure_filename
                    import os
                    filename = secure_filename(image.filename)
                    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
                    filename = f"{timestamp}_{filename}"
                    upload_folder = 'static/uploads/vendor_items'
                    os.makedirs(upload_folder, exist_ok=True)
                    image.save(os.path.join(upload_folder, filename))
                    image_url = f"/static/uploads/vendor_items/{filename}"
            
            vendor_item = VendorItem(
                vendor_id=current_user.user_id,
                name=request.form.get('name').strip(),
                image_url=image_url,
                bulk_price=float(request.form.get('bulk_price')),
                min_order_quantity=int(request.form.get('min_order_quantity', 10)),
                preparation_hours=int(request.form.get('preparation_hours', 24)),
                food_type=request.form.get('food_type', 'veg'),
                description=request.form.get('description', '').strip() or None,
                availability_status=request.form.get('availability_status') == 'on'
            )
            
            db.session.add(vendor_item)
            db.session.commit()
            
            flash(f'{vendor_item.name} added successfully!', 'success')
            return redirect(url_for('vendor.manage_items'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while adding the item.', 'danger')
            print(f"Add vendor item error: {e}")
    
    return render_template('vendor/add_item.html')


@vendor_bp.route('/edit-item/<int:item_id>', methods=['GET', 'POST'])
@vendor_only
def edit_item(item_id):
    """Edit existing vendor item"""
    vendor_item = VendorItem.query.get_or_404(item_id)
    
    # Verify item belongs to current vendor
    if vendor_item.vendor_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('vendor.manage_items'))
    
    if request.method == 'POST':
        try:
            # Handle image upload
            if 'image' in request.files:
                image = request.files['image']
                if image and image.filename:
                    from werkzeug.utils import secure_filename
                    import os
                    filename = secure_filename(image.filename)
                    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
                    filename = f"{timestamp}_{filename}"
                    upload_folder = 'static/uploads/vendor_items'
                    os.makedirs(upload_folder, exist_ok=True)
                    image.save(os.path.join(upload_folder, filename))
                    vendor_item.image_url = f"/static/uploads/vendor_items/{filename}"
            
            vendor_item.name = request.form.get('name').strip()
            vendor_item.bulk_price = float(request.form.get('bulk_price'))
            vendor_item.min_order_quantity = int(request.form.get('min_order_quantity', 10))
            vendor_item.preparation_hours = int(request.form.get('preparation_hours', 24))
            vendor_item.food_type = request.form.get('food_type', 'veg')
            vendor_item.description = request.form.get('description', '').strip() or None
            vendor_item.availability_status = request.form.get('availability_status') == 'on'
            vendor_item.updated_at = datetime.utcnow()
            
            db.session.commit()
            
            flash(f'{vendor_item.name} updated successfully!', 'success')
            return redirect(url_for('vendor.manage_items'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating the item.', 'danger')
            print(f"Edit vendor item error: {e}")
    
    return render_template('vendor/edit_item.html', vendor_item=vendor_item)


@vendor_bp.route('/toggle-availability/<int:item_id>', methods=['POST'])
@vendor_only
def toggle_availability(item_id):
    """Toggle vendor item availability"""
    vendor_item = VendorItem.query.get_or_404(item_id)
    
    # Verify item belongs to current vendor
    if vendor_item.vendor_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('vendor.manage_items'))
    
    try:
        vendor_item.availability_status = not vendor_item.availability_status
        vendor_item.updated_at = datetime.utcnow()
        db.session.commit()
        
        status = "available" if vendor_item.availability_status else "unavailable"
        flash(f'{vendor_item.name} marked as {status}.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while updating availability.', 'danger')
        print(f"Toggle availability error: {e}")
    
    return redirect(url_for('vendor.manage_items'))


@vendor_bp.route('/delete-item/<int:item_id>', methods=['POST'])
@vendor_only
def delete_item(item_id):
    """Delete vendor item"""
    vendor_item = VendorItem.query.get_or_404(item_id)
    
    # Verify item belongs to current vendor
    if vendor_item.vendor_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('vendor.manage_items'))
    
    try:
        item_name = vendor_item.name
        db.session.delete(vendor_item)
        db.session.commit()
        flash(f'{item_name} deleted successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while deleting the item.', 'danger')
        print(f"Delete item error: {e}")
    
    return redirect(url_for('vendor.manage_items'))


@vendor_bp.route('/pending-orders')
@vendor_only
def pending_orders():
    """View pending orders awaiting payment verification"""
    from models.vendor_order import VendorOrder
    
    page = request.args.get('page', 1, type=int)
    
    # Get pending orders
    pagination = VendorOrder.query.filter_by(vendor_id=current_user.user_id, order_status='Pending')\
                                  .order_by(VendorOrder.created_at.desc())\
                                  .paginate(page=page, per_page=15, error_out=False)
    
    pending_orders = pagination.items
    
    return render_template('vendor/pending_orders.html',
                         pending_orders=pending_orders,
                         pagination=pagination)


@vendor_bp.route('/verify-payment/<int:order_id>', methods=['POST'])
@vendor_only
def verify_payment(order_id):
    """Verify payment and confirm order"""
    from models.vendor_order import VendorOrder
    
    order = VendorOrder.query.get_or_404(order_id)
    
    if order.vendor_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('vendor.pending_orders'))
    
    if order.order_status != 'Pending':
        flash('Order is not pending verification.', 'warning')
        return redirect(url_for('vendor.pending_orders'))
    
    try:
        order.order_status = 'Confirmed'
        order.updated_at = datetime.utcnow()
        db.session.commit()
        flash('Payment verified and order confirmed!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred.', 'danger')
        print(f"Verify payment error: {e}")
    
    return redirect(url_for('vendor.pending_orders'))


@vendor_bp.route('/reject-payment/<int:order_id>', methods=['POST'])
@vendor_only
def reject_payment(order_id):
    """Reject order due to invalid payment"""
    from models.vendor_order import VendorOrder
    
    order = VendorOrder.query.get_or_404(order_id)
    
    if order.vendor_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('vendor.pending_orders'))
    
    if order.order_status != 'Pending':
        flash('Order is not pending verification.', 'warning')
        return redirect(url_for('vendor.pending_orders'))
    
    try:
        order.order_status = 'Rejected'
        order.updated_at = datetime.utcnow()
        db.session.commit()
        flash('Order rejected due to invalid payment.', 'info')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred.', 'danger')
        print(f"Reject payment error: {e}")
    
    return redirect(url_for('vendor.pending_orders'))


@vendor_bp.route('/provider-orders')
@vendor_only
def provider_orders():
    """View order history (completed and cancelled orders only)"""
    from models.vendor_order import VendorOrder
    
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    
    # Get orders for vendor's items - only completed and cancelled
    query = VendorOrder.query.filter_by(vendor_id=current_user.user_id)\
                             .filter(VendorOrder.order_status.in_(['Delivered', 'Cancelled']))
    
    # Apply status filter
    if status_filter:
        query = query.filter_by(order_status=status_filter)
    
    pagination = query.order_by(VendorOrder.created_at.desc()).paginate(
        page=page, per_page=15, error_out=False
    )
    
    provider_orders = pagination.items
    
    # Get statuses for filter
    statuses = ['Delivered', 'Cancelled']
    
    return render_template('vendor/order_history.html',
                         provider_orders=provider_orders,
                         pagination=pagination,
                         statuses=statuses,
                         current_status=status_filter)


@vendor_bp.route('/confirm-order/<int:order_id>', methods=['POST'])
@vendor_only
def confirm_order(order_id):
    """Confirm a provider order"""
    from models.vendor_order import VendorOrder
    
    order = VendorOrder.query.get_or_404(order_id)
    
    if order.vendor_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('vendor.provider_orders'))
    
    if order.order_status != 'Pending':
        flash('Can only confirm pending orders.', 'warning')
        return redirect(url_for('vendor.provider_orders'))
    
    try:
        order.order_status = 'Confirmed'
        order.updated_at = datetime.utcnow()
        db.session.commit()
        flash('Order confirmed successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred.', 'danger')
        print(f"Confirm order error: {e}")
    
    return redirect(url_for('vendor.provider_orders'))


@vendor_bp.route('/cancel-order/<int:order_id>', methods=['POST'])
@vendor_only
def cancel_order(order_id):
    """Cancel a provider order"""
    from models.vendor_order import VendorOrder
    
    order = VendorOrder.query.get_or_404(order_id)
    
    if order.vendor_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('vendor.provider_orders'))
    
    if order.order_status not in ['Pending', 'Confirmed']:
        flash('Cannot cancel this order.', 'warning')
        return redirect(url_for('vendor.provider_orders'))
    
    try:
        order.order_status = 'Cancelled'
        order.updated_at = datetime.utcnow()
        db.session.commit()
        flash('Order cancelled.', 'info')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred.', 'danger')
        print(f"Cancel order error: {e}")
    
    return redirect(url_for('vendor.provider_orders'))


@vendor_bp.route('/mark-delivered/<int:order_id>', methods=['POST'])
@vendor_only
def mark_delivered(order_id):
    """Mark order as delivered"""
    from models.vendor_order import VendorOrder
    
    order = VendorOrder.query.get_or_404(order_id)
    
    if order.vendor_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('vendor.provider_orders'))
    
    if order.order_status != 'Confirmed':
        flash('Can only mark confirmed orders as delivered.', 'warning')
        return redirect(url_for('vendor.provider_orders'))
    
    try:
        order.order_status = 'Delivered'
        order.updated_at = datetime.utcnow()
        db.session.commit()
        flash('Order marked as delivered.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred.', 'danger')
        print(f"Mark delivered error: {e}")
    
    return redirect(url_for('vendor.provider_orders'))


@vendor_bp.route('/analytics')
@vendor_only
def analytics():
    """View vendor analytics and reports"""
    from models.vendor_order import VendorOrder
    
    # Date range for reports (last 30 days)
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=30)
    
    # Total items and providers
    total_items = VendorItem.query.filter_by(vendor_id=current_user.user_id).count()
    
    # Total orders received
    total_orders = VendorOrder.query.filter_by(vendor_id=current_user.user_id).count()
    
    # Active providers ordering from this vendor
    active_providers = db.session.query(VendorOrder.provider_id)\
                                 .filter(VendorOrder.vendor_id == current_user.user_id)\
                                 .distinct().count()
    
    # Total revenue from orders
    total_revenue = db.session.query(func.sum(VendorOrder.total_amount))\
                             .filter(VendorOrder.vendor_id == current_user.user_id)\
                             .filter(VendorOrder.order_status == 'Delivered')\
                             .scalar() or 0.0
    
    # Top selling items
    top_items = db.session.query(
                    VendorItem.name,
                    func.sum(VendorOrder.quantity).label('total_quantity'),
                    func.sum(VendorOrder.total_amount).label('total_revenue')
                )\
                .join(VendorOrder)\
                .filter(VendorItem.vendor_id == current_user.user_id)\
                .filter(VendorOrder.order_status == 'Delivered')\
                .group_by(VendorItem.item_id)\
                .order_by(func.sum(VendorOrder.quantity).desc())\
                .limit(10)\
                .all()
    
    # Top providers by order volume
    top_providers = db.session.query(
                        User.name,
                        User.company_name,
                        func.sum(VendorOrder.quantity).label('total_ordered'),
                        func.sum(VendorOrder.total_amount).label('total_spent')
                    )\
                    .join(VendorOrder, User.user_id == VendorOrder.provider_id)\
                    .filter(VendorOrder.vendor_id == current_user.user_id)\
                    .filter(VendorOrder.order_status == 'Delivered')\
                    .group_by(User.user_id)\
                    .order_by(func.sum(VendorOrder.total_amount).desc())\
                    .limit(10)\
                    .all()
    
    return render_template('vendor/analytics.html',
                         total_items=total_items,
                         total_orders=total_orders,
                         active_providers=active_providers,
                         total_revenue=total_revenue,
                         top_items=top_items,
                         top_providers=top_providers,
                         start_date=start_date,
                         end_date=end_date)


@vendor_bp.route('/profile', methods=['GET', 'POST'])
@vendor_only
def profile():
    """Update vendor profile"""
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
            
            # Update UPI ID
            upi_id = request.form.get('upi_id', '').strip()
            if upi_id:
                current_user.upi_id = upi_id
            
            # Update other fields
            current_user.name = request.form.get('name').strip()
            current_user.state = request.form.get('state')
            current_user.city = request.form.get('city')
            current_user.address = request.form.get('address', '').strip() or None
            
            db.session.commit()
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('vendor.profile'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating your profile.', 'danger')
            print(f"Profile update error: {e}")
    
    from utils.location_data import get_all_states, get_cities_by_state
    states = get_all_states()
    cities = get_cities_by_state(current_user.state) if current_user.state else []
    
    return render_template('vendor/profile.html', states=states, cities=cities)