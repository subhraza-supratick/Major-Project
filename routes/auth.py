from flask import Blueprint, render_template, redirect, url_for, flash, request, session, jsonify
from flask_login import login_user, logout_user, current_user, login_required
from models import db
from models.user import User
from forms.auth_forms import RegistrationForm, LoginForm
from utils.decorators import anonymous_required
from utils.location_data import get_cities_by_state

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/register', methods=['GET', 'POST'])
@anonymous_required
def register():
    """User registration route"""
    form = RegistrationForm()
    
    if form.validate_on_submit():
        # Create new user with selected company, state and city
        company_name = form.company_name.data if form.role.data != 'vendor' and form.company_name.data else None
        state = form.state.data if form.state.data else None
        city = form.city.data if form.city.data else None
        
        # Get coordinates from form (optional)
        latitude = request.form.get('latitude', type=float)
        longitude = request.form.get('longitude', type=float)
        
        # Get address (for vendors)
        address = form.address.data.strip() if form.address.data else None
        
        user = User(
            name=form.name.data.strip(),
            email=form.email.data.lower().strip(),
            role=form.role.data,
            company_name=company_name,
            state=state,
            city=city,
            address=address,
            latitude=latitude,
            longitude=longitude
        )
        user.set_password(form.password.data)
        
        try:
            db.session.add(user)
            db.session.commit()
            
            flash(f'Account created successfully! Welcome, {user.name}!', 'success')
            
            # Log the user in automatically
            login_user(user)
            
            # Redirect based on role
            if user.role == 'user':
                return redirect(url_for('user.dashboard'))
            elif user.role == 'provider':
                return redirect(url_for('provider.dashboard'))
            elif user.role == 'vendor':
                return redirect(url_for('vendor.dashboard'))
            else:
                return redirect(url_for('admin.dashboard'))
                
        except Exception as e:
            db.session.rollback()
            flash('An error occurred during registration. Please try again.', 'danger')
            print(f"Registration error: {e}")
    else:
        # Debug form errors
        if form.errors:
            for field, errors in form.errors.items():
                for error in errors:
                    flash(f"{field}: {error}", 'danger')
    
    return render_template('auth/register.html', form=form)


@auth_bp.route('/login', methods=['GET', 'POST'])
@anonymous_required
def login():
    """User login route"""
    form = LoginForm()
    
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        password = form.password.data
        
        # Find user by email
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            if not user.is_active:
                flash('Your account has been deactivated. Please contact admin.', 'danger')
                return redirect(url_for('auth.login'))
            
            # Log the user in
            login_user(user)
            flash(f'Welcome back, {user.name}!', 'success')
            
            # Handle next parameter for redirect after login
            next_page = request.args.get('next')
            if next_page:
                from urllib.parse import urlparse
                parsed = urlparse(next_page)
                # Only follow relative (same-origin) URLs to prevent open-redirect
                if not parsed.scheme and not parsed.netloc:
                    return redirect(next_page)
            
            # Redirect based on role
            if user.role == 'user':
                return redirect(url_for('user.dashboard'))
            elif user.role == 'provider':
                return redirect(url_for('provider.dashboard'))
            elif user.role == 'vendor':
                return redirect(url_for('vendor.dashboard'))
            else:
                return redirect(url_for('admin.dashboard'))
        else:
            flash('Invalid email or password. Please try again.', 'danger')
    
    return render_template('auth/login.html', form=form)



@auth_bp.route('/logout')
def logout():
    """User logout route"""
    session.clear()
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))


@auth_bp.route('/get-cities/<state>')
def get_cities(state):
    """AJAX endpoint to get cities for selected state"""
    cities = get_cities_by_state(state)
    return jsonify([{'value': city, 'text': city} for city in cities])


@auth_bp.route('/force-logout')
def force_logout():
    """Force logout route for edge cases"""
    session.clear()
    logout_user()
    flash('Session cleared. You have been logged out.', 'info')
    return redirect(url_for('index'))





