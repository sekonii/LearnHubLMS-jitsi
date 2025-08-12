from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import login_required, current_user
from functools import wraps
from app import db
from models import Product, Category, Order, OrderItem
from forms import CheckoutForm, AddToCartForm
from datetime import datetime
import uuid

customer_bp = Blueprint('customer', __name__)

def customer_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'customer':
            flash('Access denied. Customer account required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@customer_bp.route('/dashboard')
@login_required
@customer_required
def dashboard():
    recent_orders = Order.query.filter_by(customer_id=current_user.id).order_by(
        Order.created_at.desc()
    ).limit(5).all()
    
    return render_template('customer/dashboard.html', recent_orders=recent_orders)

@customer_bp.route('/products')
@login_required
@customer_required
def products():
    page = request.args.get('page', 1, type=int)
    category_filter = request.args.get('category')
    search = request.args.get('search', '')
    
    query = Product.query.filter_by(active=True).filter(Product.stock_quantity > 0)
    
    if category_filter:
        query = query.filter_by(category_id=category_filter)
    
    if search:
        query = query.filter(
            Product.name.contains(search) | 
            Product.description.contains(search)
        )
    
    products = query.paginate(page=page, per_page=12, error_out=False)
    categories = Category.query.all()
    
    return render_template('customer/products.html', 
                         products=products, 
                         categories=categories,
                         selected_category=category_filter,
                         search_term=search)

@customer_bp.route('/add-to-cart', methods=['POST'])
@login_required
@customer_required
def add_to_cart():
    form = AddToCartForm()
    if form.validate_on_submit():
        product_id = form.product_id.data
        quantity = form.quantity.data
        
        product = Product.query.get_or_404(product_id)
        
        if product.stock_quantity < quantity:
            flash(f'Only {product.stock_quantity} items available in stock', 'warning')
            return redirect(url_for('customer.products'))
        
        # Initialize cart if not exists
        if 'cart' not in session:
            session['cart'] = {}
        
        cart = session['cart']
        
        if str(product_id) in cart:
            cart[str(product_id)]['quantity'] += quantity
        else:
            cart[str(product_id)] = {
                'quantity': quantity,
                'name': product.name,
                'price': float(product.price)
            }
        
        session['cart'] = cart
        session.modified = True
        
        flash(f'{product.name} added to cart', 'success')
    
    return redirect(url_for('customer.products'))

@customer_bp.route('/cart')
@login_required
@customer_required
def cart():
    cart = session.get('cart', {})
    cart_items = []
    total = 0
    
    for product_id, item in cart.items():
        product = Product.query.get(int(product_id))
        if product and product.active:
            cart_item = {
                'product_id': product_id,
                'product': product,
                'quantity': item['quantity'],
                'subtotal': item['quantity'] * product.price
            }
            cart_items.append(cart_item)
            total += cart_item['subtotal']
    
    return render_template('customer/cart.html', cart_items=cart_items, total=total)

@customer_bp.route('/update-cart', methods=['POST'])
@login_required
@customer_required
def update_cart():
    product_id = request.form.get('product_id')
    quantity = int(request.form.get('quantity', 0))
    
    if 'cart' in session and product_id in session['cart']:
        if quantity > 0:
            product = Product.query.get(int(product_id))
            if product.stock_quantity >= quantity:
                session['cart'][product_id]['quantity'] = quantity
                flash('Cart updated', 'success')
            else:
                flash(f'Only {product.stock_quantity} items available', 'warning')
        else:
            del session['cart'][product_id]
            flash('Item removed from cart', 'info')
        
        session.modified = True
    
    return redirect(url_for('customer.cart'))

@customer_bp.route('/remove-from-cart/<product_id>')
@login_required
@customer_required
def remove_from_cart(product_id):
    if 'cart' in session and product_id in session['cart']:
        del session['cart'][product_id]
        session.modified = True
        flash('Item removed from cart', 'info')
    
    return redirect(url_for('customer.cart'))

@customer_bp.route('/checkout', methods=['GET', 'POST'])
@login_required
@customer_required
def checkout():
    cart = session.get('cart', {})
    
    if not cart:
        flash('Your cart is empty', 'warning')
        return redirect(url_for('customer.products'))
    
    form = CheckoutForm()
    
    if form.validate_on_submit():
        # Generate unique order number
        import time
        order_number = f'ORD{int(time.time())}{current_user.id}'
        
        total_amount = 0
        order_items = []
        
        # Process cart items first to calculate total
        for product_id, item in cart.items():
            try:
                product_id_int = int(product_id)
                quantity = int(item['quantity'])
            except (ValueError, TypeError):
                flash('Invalid cart data', 'error')
                return redirect(url_for('customer.cart'))
            
            product = Product.query.get(product_id_int)
            
            if not product or not product.active:
                flash(f'Product no longer available', 'error')
                return redirect(url_for('customer.cart'))
            
            if product.stock_quantity < quantity:
                flash(f'Insufficient stock for {product.name}', 'error')
                return redirect(url_for('customer.cart'))
            
            # Create order item
            unit_price = float(product.price)
            total_price = quantity * unit_price
            
            order_item = OrderItem(
                product_id=product.id,
                quantity=quantity,
                unit_price=unit_price,
                total_price=total_price
            )
            
            order_items.append(order_item)
            total_amount += total_price
            
            # Update stock
            product.stock_quantity -= quantity
        
        # Create order with all required fields
        order = Order(
            order_number=order_number,
            customer_id=current_user.id,
            staff_id=None,
            total_amount=total_amount,
            tax_amount=0,
            discount_amount=0,
            payment_method=form.payment_method.data,
            status='completed'
        )
        
        # Add order items to the order
        order.order_items = order_items
        
        db.session.add(order)
        db.session.commit()
        
        # Clear cart
        session.pop('cart', None)
        session.modified = True
        
        flash('Order placed successfully!', 'success')
        return redirect(url_for('customer.order_confirmation', order_id=order.id))
    
    # Calculate cart total for display
    cart_items = []
    total = 0
    
    for product_id, item in cart.items():
        product = Product.query.get(int(product_id))
        if product:
            subtotal = item['quantity'] * product.price
            cart_items.append({
                'product': product,
                'quantity': item['quantity'],
                'subtotal': subtotal
            })
            total += subtotal
    
    return render_template('customer/checkout.html', form=form, cart_items=cart_items, total=total)

@customer_bp.route('/order-confirmation/<int:order_id>')
@login_required
@customer_required
def order_confirmation(order_id):
    order = Order.query.filter_by(id=order_id, customer_id=current_user.id).first_or_404()
    return render_template('customer/order_confirmation.html', order=order)
