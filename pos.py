from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from functools import wraps
from app import db
from models import Product, Order, OrderItem, User
from datetime import datetime

pos_bp = Blueprint('pos', __name__)

def staff_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role not in ['staff', 'admin']:
            flash('Access denied. Staff privileges required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@pos_bp.route('/')
@login_required
@staff_required
def pos():
    return render_template('staff/pos.html')

@pos_bp.route('/search-product')
@login_required
@staff_required
def search_product():
    query = request.args.get('q', '').strip()
    
    if not query:
        return jsonify([])
    
    products = Product.query.filter(
        Product.active == True,
        Product.stock_quantity > 0,
        (Product.name.contains(query) | 
         Product.sku.contains(query) | 
         Product.barcode.contains(query))
    ).limit(10).all()
    
    results = []
    for product in products:
        results.append({
            'id': product.id,
            'name': product.name,
            'sku': product.sku,
            'price': float(product.price),
            'stock': product.stock_quantity
        })
    
    return jsonify(results)

@pos_bp.route('/search-customer')
@login_required
@staff_required
def search_customer():
    query = request.args.get('q', '').strip()
    
    if not query:
        return jsonify([])
    
    customers = User.query.filter(
        User.role == 'customer',
        User.active == True,
        (User.username.contains(query) | 
         User.first_name.contains(query) | 
         User.last_name.contains(query) |
         User.email.contains(query))
    ).limit(10).all()
    
    results = []
    for customer in customers:
        results.append({
            'id': customer.id,
            'name': f'{customer.first_name} {customer.last_name}',
            'username': customer.username,
            'email': customer.email
        })
    
    return jsonify(results)

@pos_bp.route('/recent-transactions')
@login_required
@staff_required
def recent_transactions():
    transactions = Order.query.filter_by(staff_id=current_user.id).order_by(
        Order.created_at.desc()
    ).limit(5).all()
    
    results = []
    for order in transactions:
        customer_name = 'Walk-in Customer'
        if order.customer:
            customer_name = f'{order.customer.first_name} {order.customer.last_name}'
        
        results.append({
            'id': order.id,
            'customer_name': customer_name,
            'total': float(order.total_amount),
            'created_at': order.created_at.strftime('%Y-%m-%d %H:%M')
        })
    
    return jsonify(results)

@pos_bp.route('/process-sale', methods=['POST'])
@login_required
@staff_required
def process_sale():
    data = request.get_json()
    
    try:
        items = data.get('items', [])
        customer_id = data.get('customer_id')
        payment_method = data.get('payment_method', 'cash')
        
        if not items:
            return jsonify({'success': False, 'message': 'No items in cart'})
        
        # Validate payment method
        if payment_method not in ['cash', 'card', 'online']:
            payment_method = 'cash'
        
        # Validate customer if provided
        if customer_id:
            try:
                customer_id = int(customer_id)
                customer = User.query.filter_by(id=customer_id, role='customer', active=True).first()
                if not customer:
                    customer_id = None
            except (ValueError, TypeError):
                customer_id = None
        
        # Generate unique order number
        import time
        order_number = f'POS{int(time.time())}{current_user.id}'
        
        total_amount = 0
        order_items = []
        
        # Process items first to calculate total
        for item in items:
            try:
                product_id = int(item['product_id'])
                quantity = int(item['quantity'])
            except (ValueError, TypeError, KeyError):
                return jsonify({'success': False, 'message': 'Invalid item data'})
            
            if quantity <= 0:
                return jsonify({'success': False, 'message': 'Invalid quantity'})
            
            product = Product.query.get(product_id)
            
            if not product or not product.active:
                return jsonify({'success': False, 'message': f'Product {product_id} not found'})
            
            if product.stock_quantity < quantity:
                return jsonify({'success': False, 'message': f'Insufficient stock for {product.name}'})
            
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
            customer_id=customer_id,
            staff_id=current_user.id,
            total_amount=total_amount,
            tax_amount=0,
            discount_amount=0,
            payment_method=payment_method,
            status='completed'
        )
        
        # Add order items to the order
        order.order_items = order_items
        
        db.session.add(order)
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': 'Sale processed successfully',
            'order_id': order.id,
            'order_number': order.order_number,
            'total': float(total_amount)
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Database error: {str(e)}'})

@pos_bp.route('/receipt/<int:order_id>')
@login_required
@staff_required
def receipt(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('receipt.html', order=order)
