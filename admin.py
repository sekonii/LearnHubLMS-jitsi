from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from functools import wraps
from app import db
from models import User, Product, Category, Supplier, Order, PurchaseOrder, PurchaseOrderItem
from forms import UserForm, ProductForm, CategoryForm, SupplierForm, PurchaseOrderForm
from datetime import datetime

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    # Dashboard statistics
    total_users = User.query.count()
    total_products = Product.query.count()
    total_orders = Order.query.count()
    low_stock_products = Product.query.filter(Product.stock_quantity <= Product.min_stock_level).count()
    pending_pos = PurchaseOrder.query.filter_by(status='pending').count()
    
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(5).all()
    
    return render_template('admin/dashboard.html',
                         total_users=total_users,
                         total_products=total_products,
                         total_orders=total_orders,
                         low_stock_products=low_stock_products,
                         pending_pos=pending_pos,
                         recent_orders=recent_orders)

@admin_bp.route('/users')
@login_required
@admin_required
def users():
    page = request.args.get('page', 1, type=int)
    users = User.query.paginate(page=page, per_page=20, error_out=False)
    return render_template('admin/users.html', users=users)

@admin_bp.route('/users/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_user():
    form = UserForm()
    if form.validate_on_submit():
        # Check if username or email already exists
        existing_user = User.query.filter(
            (User.username == form.username.data) | 
            (User.email == form.email.data)
        ).first()
        
        if existing_user:
            flash('Username or email already exists', 'danger')
            return render_template('admin/user_form.html', form=form, title='Add User')
        
        user = User(
            username=form.username.data,
            email=form.email.data,
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            phone=form.phone.data,
            role=form.role.data
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        flash('User created successfully', 'success')
        return redirect(url_for('admin.users'))
    
    return render_template('admin/user_form.html', form=form, title='Add User')

@admin_bp.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    form = UserForm(obj=user)
    
    if form.validate_on_submit():
        # Check if username or email already exists (excluding current user)
        existing_user = User.query.filter(
            (User.username == form.username.data) | 
            (User.email == form.email.data),
            User.id != user_id
        ).first()
        
        if existing_user:
            flash('Username or email already exists', 'danger')
            return render_template('admin/user_form.html', form=form, title='Edit User', user=user)
        
        user.username = form.username.data
        user.email = form.email.data
        user.first_name = form.first_name.data
        user.last_name = form.last_name.data
        user.phone = form.phone.data
        user.role = form.role.data
        
        if form.password.data:
            user.set_password(form.password.data)
        
        db.session.commit()
        flash('User updated successfully', 'success')
        return redirect(url_for('admin.users'))
    
    return render_template('admin/user_form.html', form=form, title='Edit User', user=user)

@admin_bp.route('/users/<int:user_id>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('Cannot deactivate your own account', 'danger')
    else:
        user.active = not user.active
        db.session.commit()
        status = 'activated' if user.active else 'deactivated'
        flash(f'User {status} successfully', 'success')
    
    return redirect(url_for('admin.users'))

@admin_bp.route('/inventory')
@login_required
@admin_required
def inventory():
    page = request.args.get('page', 1, type=int)
    products = Product.query.paginate(page=page, per_page=20, error_out=False)
    return render_template('admin/inventory.html', products=products)

@admin_bp.route('/inventory/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_product():
    form = ProductForm()
    if form.validate_on_submit():
        # Check if SKU already exists
        existing_product = Product.query.filter_by(sku=form.sku.data).first()
        if existing_product:
            flash('SKU already exists', 'danger')
            return render_template('admin/product_form.html', form=form, title='Add Product')
        
        product = Product(
            name=form.name.data,
            description=form.description.data,
            sku=form.sku.data,
            barcode=form.barcode.data,
            price=form.price.data,
            cost_price=form.cost_price.data,
            stock_quantity=form.stock_quantity.data,
            min_stock_level=form.min_stock_level.data,
            category_id=form.category_id.data,
            supplier_id=form.supplier_id.data
        )
        
        db.session.add(product)
        db.session.commit()
        flash('Product created successfully', 'success')
        return redirect(url_for('admin.inventory'))
    
    return render_template('admin/product_form.html', form=form, title='Add Product')

@admin_bp.route('/inventory/<int:product_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    form = ProductForm(obj=product)
    
    if form.validate_on_submit():
        # Check if SKU already exists (excluding current product)
        existing_product = Product.query.filter(
            Product.sku == form.sku.data,
            Product.id != product_id
        ).first()
        
        if existing_product:
            flash('SKU already exists', 'danger')
            return render_template('admin/product_form.html', form=form, title='Edit Product', product=product)
        
        product.name = form.name.data
        product.description = form.description.data
        product.sku = form.sku.data
        product.barcode = form.barcode.data
        product.price = form.price.data
        product.cost_price = form.cost_price.data
        product.stock_quantity = form.stock_quantity.data
        product.min_stock_level = form.min_stock_level.data
        product.category_id = form.category_id.data
        product.supplier_id = form.supplier_id.data
        product.updated_at = datetime.utcnow()
        
        db.session.commit()
        flash('Product updated successfully', 'success')
        return redirect(url_for('admin.inventory'))
    
    return render_template('admin/product_form.html', form=form, title='Edit Product', product=product)

@admin_bp.route('/inventory/<int:product_id>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_product(product_id):
    product = Product.query.get_or_404(product_id)
    product.is_active = not product.is_active
    db.session.commit()
    
    status = 'activated' if product.is_active else 'deactivated'
    flash(f'Product {status} successfully', 'success')
    return redirect(url_for('admin.inventory'))

@admin_bp.route('/suppliers')
@login_required
@admin_required
def suppliers():
    suppliers = Supplier.query.all()
    return render_template('admin/suppliers.html', suppliers=suppliers)

@admin_bp.route('/suppliers/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_supplier():
    form = SupplierForm()
    if form.validate_on_submit():
        supplier = Supplier(
            name=form.name.data,
            contact_person=form.contact_person.data,
            email=form.email.data,
            phone=form.phone.data,
            address=form.address.data
        )
        
        db.session.add(supplier)
        db.session.commit()
        flash('Supplier created successfully', 'success')
        return redirect(url_for('admin.suppliers'))
    
    return render_template('admin/supplier_form.html', form=form, title='Add Supplier')

@admin_bp.route('/purchase-orders')
@login_required
@admin_required
def purchase_orders():
    page = request.args.get('page', 1, type=int)
    orders = PurchaseOrder.query.order_by(PurchaseOrder.order_date.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    return render_template('admin/purchase_orders.html', orders=orders)

@admin_bp.route('/purchase-orders/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_purchase_order():
    form = PurchaseOrderForm()
    if form.validate_on_submit():
        # Generate PO number
        last_po = PurchaseOrder.query.order_by(PurchaseOrder.id.desc()).first()
        po_number = f'PO{(last_po.id + 1 if last_po else 1):04d}'
        
        po = PurchaseOrder(
            po_number=po_number,
            supplier_id=form.supplier_id.data,
            admin_id=current_user.id,
            total_amount=0,
            expected_date=form.expected_date.data
        )
        
        db.session.add(po)
        db.session.commit()
        flash('Purchase order created successfully', 'success')
        return redirect(url_for('admin.edit_purchase_order', po_id=po.id))
    
    return render_template('admin/purchase_order_form.html', form=form, title='Create Purchase Order')

@admin_bp.route('/purchase-orders/<int:po_id>/edit')
@login_required
@admin_required
def edit_purchase_order(po_id):
    po = PurchaseOrder.query.get_or_404(po_id)
    supplier_products = Product.query.filter_by(supplier_id=po.supplier_id, is_active=True).all()
    return render_template('admin/edit_purchase_order.html', po=po, supplier_products=supplier_products)

@admin_bp.route('/purchase-orders/<int:po_id>/add-item', methods=['POST'])
@login_required
@admin_required
def add_po_item(po_id):
    po = PurchaseOrder.query.get_or_404(po_id)
    
    if po.status != 'pending':
        flash('Cannot modify completed purchase order', 'danger')
        return redirect(url_for('admin.edit_purchase_order', po_id=po_id))
    
    product_id = request.form.get('product_id', type=int)
    quantity = request.form.get('quantity', type=int)
    
    product = Product.query.get_or_404(product_id)
    
    # Check if item already exists
    existing_item = PurchaseOrderItem.query.filter_by(
        purchase_order_id=po_id, product_id=product_id
    ).first()
    
    if existing_item:
        existing_item.quantity_ordered += quantity
        existing_item.total_cost = existing_item.quantity_ordered * existing_item.unit_cost
    else:
        po_item = PurchaseOrderItem(
            purchase_order_id=po_id,
            product_id=product_id,
            quantity_ordered=quantity,
            unit_cost=product.cost_price,
            total_cost=quantity * product.cost_price
        )
        db.session.add(po_item)
    
    # Update PO total
    po.total_amount = sum(item.total_cost for item in po.purchase_order_items)
    db.session.commit()
    
    flash('Item added to purchase order', 'success')
    return redirect(url_for('admin.edit_purchase_order', po_id=po_id))

@admin_bp.route('/purchase-orders/<int:po_id>/receive', methods=['POST'])
@login_required
@admin_required
def receive_purchase_order(po_id):
    po = PurchaseOrder.query.get_or_404(po_id)
    
    if po.status == 'received':
        flash('Purchase order already received', 'warning')
        return redirect(url_for('admin.purchase_orders'))
    
    # Update inventory for all items
    for item in po.purchase_order_items:
        product = item.product
        product.stock_quantity += item.quantity_ordered
        item.quantity_received = item.quantity_ordered
    
    po.status = 'received'
    po.received_date = datetime.utcnow()
    
    db.session.commit()
    flash('Purchase order received and inventory updated', 'success')
    return redirect(url_for('admin.purchase_orders'))
