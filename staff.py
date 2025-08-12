from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from functools import wraps
from models import Product, Category, Order

staff_bp = Blueprint('staff', __name__)

def staff_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role not in ['staff', 'admin']:
            flash('Access denied. Staff privileges required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@staff_bp.route('/dashboard')
@login_required
@staff_required
def dashboard():
    # Dashboard statistics for staff
    total_products = Product.query.filter_by(active=True).count()
    low_stock_products = Product.query.filter(
        Product.stock_quantity <= Product.min_stock_level,
        Product.active == True
    ).count()
    
    recent_orders = Order.query.filter_by(staff_id=current_user.id).order_by(
        Order.created_at.desc()
    ).limit(5).all()
    
    return render_template('staff/dashboard.html',
                         total_products=total_products,
                         low_stock_products=low_stock_products,
                         recent_orders=recent_orders)

@staff_bp.route('/pos')
@login_required
@staff_required
def pos():
    return render_template('staff/pos.html')

@staff_bp.route('/inventory')
@login_required
@staff_required
def inventory():
    page = request.args.get('page', 1, type=int)
    category_filter = request.args.get('category')
    search = request.args.get('search', '')
    
    query = Product.query.filter_by(active=True)
    
    if category_filter:
        query = query.filter_by(category_id=category_filter)
    
    if search:
        query = query.filter(
            Product.name.contains(search) | 
            Product.sku.contains(search) |
            Product.barcode.contains(search)
        )
    
    products = query.paginate(page=page, per_page=20, error_out=False)
    categories = Category.query.all()
    
    return render_template('staff/inventory.html', 
                         products=products, 
                         categories=categories,
                         selected_category=category_filter,
                         search_term=search)
