from app import db
from models import User, Category, Supplier, Product, Order, OrderItem, PurchaseOrder, PurchaseOrderItem
from datetime import datetime, timedelta
import random

def seed_database():
    # Check if data already exists
    if User.query.count() > 0:
        return
    
    print("Seeding database with demo data...")
    
    # Create users
    admin = User(
        username='admin',
        email='admin@supermarket.com',
        role='admin',
        first_name='System',
        last_name='Administrator',
        phone='+1234567890'
    )
    admin.set_password('admin123')
    
    staff1 = User(
        username='staff',
        email='staff@supermarket.com',
        role='staff',
        first_name='John',
        last_name='Smith',
        phone='+1234567891'
    )
    staff1.set_password('staff123')
    
    staff2 = User(
        username='cashier1',
        email='cashier1@supermarket.com',
        role='staff',
        first_name='Jane',
        last_name='Doe',
        phone='+1234567892'
    )
    staff2.set_password('staff123')
    
    customer = User(
        username='customer',
        email='customer@email.com',
        role='customer',
        first_name='Alice',
        last_name='Johnson',
        phone='+1234567893'
    )
    customer.set_password('cust123')
    
    # Create additional customers
    customers_data = [
        ('bob_wilson', 'bob@email.com', 'Bob', 'Wilson', '+1234567894'),
        ('carol_brown', 'carol@email.com', 'Carol', 'Brown', '+1234567895'),
        ('david_lee', 'david@email.com', 'David', 'Lee', '+1234567896'),
        ('emma_white', 'emma@email.com', 'Emma', 'White', '+1234567897'),
        ('frank_taylor', 'frank@email.com', 'Frank', 'Taylor', '+1234567898'),
        ('grace_martin', 'grace@email.com', 'Grace', 'Martin', '+1234567899'),
        ('henry_clark', 'henry@email.com', 'Henry', 'Clark', '+1234567800'),
        ('ivy_hall', 'ivy@email.com', 'Ivy', 'Hall', '+1234567801'),
        ('jack_king', 'jack@email.com', 'Jack', 'King', '+1234567802'),
        ('kelly_adams', 'kelly@email.com', 'Kelly', 'Adams', '+1234567803'),
        ('liam_baker', 'liam@email.com', 'Liam', 'Baker', '+1234567804'),
        ('mia_garcia', 'mia@email.com', 'Mia', 'Garcia', '+1234567805'),
        ('noah_miller', 'noah@email.com', 'Noah', 'Miller', '+1234567806'),
        ('olivia_davis', 'olivia@email.com', 'Olivia', 'Davis', '+1234567807'),
        ('peter_rodriguez', 'peter@email.com', 'Peter', 'Rodriguez', '+1234567808')
    ]
    
    additional_customers = []
    for username, email, first_name, last_name, phone in customers_data:
        cust = User(
            username=username,
            email=email,
            role='customer',
            first_name=first_name,
            last_name=last_name,
            phone=phone
        )
        cust.set_password('cust123')
        additional_customers.append(cust)
    
    db.session.add_all([admin, staff1, staff2, customer] + additional_customers)
    
    # Create categories
    categories_data = [
        ('Fruits & Vegetables', 'Fresh fruits and vegetables'),
        ('Dairy & Eggs', 'Milk, cheese, yogurt, and eggs'),
        ('Meat & Seafood', 'Fresh meat, poultry, and seafood'),
        ('Bakery', 'Fresh bread, pastries, and baked goods'),
        ('Beverages', 'Soft drinks, juices, water, and alcoholic beverages'),
        ('Snacks & Confectionery', 'Chips, cookies, candy, and snacks'),
        ('Pantry Staples', 'Rice, pasta, oil, spices, and canned goods'),
        ('Frozen Foods', 'Frozen vegetables, meals, and ice cream'),
        ('Personal Care', 'Toiletries, hygiene products, and cosmetics'),
        ('Household Items', 'Cleaning supplies, paper products, and home goods')
    ]
    
    categories = []
    for name, description in categories_data:
        category = Category(name=name, description=description)
        categories.append(category)
    
    db.session.add_all(categories)
    
    # Create suppliers
    suppliers_data = [
        ('Fresh Farm Co.', 'Michael Green', 'orders@freshfarm.com', '+1555-0101', '123 Farm Road, Farmville'),
        ('Dairy Direct Ltd.', 'Sarah Milk', 'supply@dairydirect.com', '+1555-0102', '456 Cow Lane, Dairytown'),
        ('Ocean Catch Seafood', 'Captain Hook', 'sales@oceancatch.com', '+1555-0103', '789 Harbor View, Seaside'),
        ('Golden Bakery Supply', 'Baker Bob', 'orders@goldenbakery.com', '+1555-0104', '321 Wheat Street, Breadville'),
        ('Beverage Distributors Inc.', 'Cola Kate', 'sales@bevdist.com', '+1555-0105', '654 Soda Avenue, Drinktown'),
        ('Snack World Wholesale', 'Chip Charlie', 'orders@snackworld.com', '+1555-0106', '987 Crispy Lane, Snackville'),
        ('Pantry Plus Suppliers', 'Rice Rachel', 'supply@pantryplus.com', '+1555-0107', '147 Grain Road, Staple City'),
        ('Frozen Foods Co.', 'Ice Ivan', 'orders@frozenfood.com', '+1555-0108', '258 Cold Street, Freezer Town'),
        ('Beauty & Care Supply', 'Shampoo Sam', 'sales@beautycare.com', '+1555-0109', '369 Clean Avenue, Hygieneville'),
        ('Home Essentials Ltd.', 'Soap Sophie', 'orders@homeessentials.com', '+1555-0110', '741 Tidy Street, Cleantown'),
        ('Global Food Imports', 'Import Ian', 'sales@globalfood.com', '+1555-0111', '852 World Trade Center, Import City'),
        ('Local Organic Farms', 'Organic Olivia', 'orders@localorganic.com', '+1555-0112', '963 Green Valley, Organic Town'),
        ('Bulk Foods Warehouse', 'Bulk Bill', 'supply@bulkfoods.com', '+1555-0113', '159 Warehouse Way, Bulk City'),
        ('Specialty Goods Co.', 'Special Steve', 'orders@specialtygoods.com', '+1555-0114', '357 Unique Street, Specialty Town'),
        ('Quality Meats Supply', 'Butcher Ben', 'sales@qualitymeats.com', '+1555-0115', '468 Meat Market Lane, Protein City')
    ]
    
    suppliers = []
    for name, contact, email, phone, address in suppliers_data:
        supplier = Supplier(name=name, contact_person=contact, email=email, phone=phone, address=address)
        suppliers.append(supplier)
    
    db.session.add_all(suppliers)
    db.session.commit()  # Commit to get IDs for foreign keys
    
    # Create products
    products_data = [
        # Fruits & Vegetables
        ('Fresh Bananas', 'Organic yellow bananas', 'BAN001', '1234567890001', 2.99, 1.50, 150, 20, 1, 1),
        ('Red Apples', 'Crispy red apples', 'APP001', '1234567890002', 3.49, 2.00, 120, 15, 1, 1),
        ('Carrots', 'Fresh orange carrots', 'CAR001', '1234567890003', 1.99, 1.20, 200, 25, 1, 1),
        ('Spinach', 'Fresh green spinach leaves', 'SPI001', '1234567890004', 2.49, 1.30, 80, 10, 1, 1),
        ('Tomatoes', 'Vine-ripened tomatoes', 'TOM001', '1234567890005', 4.99, 3.00, 100, 15, 1, 1),
        
        # Dairy & Eggs
        ('Whole Milk', '1 gallon whole milk', 'MIL001', '1234567890006', 4.99, 3.50, 50, 10, 2, 2),
        ('Cheddar Cheese', 'Sharp cheddar cheese block', 'CHE001', '1234567890007', 6.99, 4.50, 40, 8, 2, 2),
        ('Greek Yogurt', 'Plain Greek yogurt', 'YOG001', '1234567890008', 5.99, 3.80, 60, 12, 2, 2),
        ('Large Eggs', 'Grade A large eggs (dozen)', 'EGG001', '1234567890009', 3.99, 2.50, 80, 15, 2, 2),
        ('Butter', 'Unsalted butter (1 lb)', 'BUT001', '1234567890010', 5.49, 3.20, 35, 8, 2, 2),
        
        # Meat & Seafood
        ('Ground Beef', 'Lean ground beef (1 lb)', 'BEE001', '1234567890011', 8.99, 6.50, 30, 5, 3, 3),
        ('Chicken Breast', 'Boneless chicken breast (1 lb)', 'CHI001', '1234567890012', 7.99, 5.80, 25, 5, 3, 3),
        ('Salmon Fillet', 'Fresh Atlantic salmon (1 lb)', 'SAL001', '1234567890013', 12.99, 9.50, 20, 3, 3, 3),
        ('Pork Chops', 'Bone-in pork chops (1 lb)', 'POR001', '1234567890014', 6.99, 4.80, 28, 5, 3, 3),
        ('Shrimp', 'Medium shrimp (1 lb)', 'SHR001', '1234567890015', 9.99, 7.20, 22, 4, 3, 3),
        
        # Bakery
        ('White Bread', 'Sliced white bread loaf', 'BRE001', '1234567890016', 2.99, 1.80, 45, 10, 4, 4),
        ('Chocolate Croissant', 'Fresh chocolate croissant', 'CRO001', '1234567890017', 2.49, 1.50, 30, 5, 4, 4),
        ('Bagels', 'Everything bagels (6 pack)', 'BAG001', '1234567890018', 4.99, 3.20, 40, 8, 4, 4),
        
        # Beverages
        ('Coca Cola', 'Coca Cola 2L bottle', 'COK001', '1234567890019', 2.99, 1.80, 100, 20, 5, 5),
        ('Orange Juice', '100% orange juice (64 oz)', 'ORA001', '1234567890020', 4.99, 3.20, 60, 12, 5, 5),
        ('Bottled Water', '24-pack bottled water', 'WAT001', '1234567890021', 6.99, 4.50, 80, 15, 5, 5),
        
        # Additional products for demonstration
        ('Potato Chips', 'Classic potato chips', 'CHI002', '1234567890022', 3.49, 2.10, 90, 15, 6, 6),
        ('Chocolate Bar', 'Milk chocolate bar', 'CHO001', '1234567890023', 1.99, 1.20, 120, 25, 6, 6),
        ('Rice', 'Long grain white rice (5 lb)', 'RIC001', '1234567890024', 5.99, 3.80, 70, 10, 7, 7),
        ('Olive Oil', 'Extra virgin olive oil', 'OIL001', '1234567890025', 8.99, 5.50, 40, 8, 7, 7)
    ]
    
    products = []
    for name, desc, sku, barcode, price, cost, stock, min_stock, cat_id, sup_id in products_data:
        product = Product(
            name=name, description=desc, sku=sku, barcode=barcode,
            price=price, cost_price=cost, stock_quantity=stock,
            min_stock_level=min_stock, category_id=cat_id, supplier_id=sup_id
        )
        products.append(product)
    
    db.session.add_all(products)
    db.session.commit()  # Commit to get product IDs
    
    # Create sample orders
    all_customers = [customer] + additional_customers
    all_products = Product.query.all()
    
    for i in range(20):  # Create 20 sample orders
        order_customer = random.choice(all_customers)
        order = Order(
            order_number=f'ORD{1000 + i}',
            customer_id=order_customer.id,
            staff_id=staff1.id if i % 2 == 0 else staff2.id,
            total_amount=0,
            payment_method=random.choice(['cash', 'card', 'online']),
            created_at=datetime.utcnow() - timedelta(days=random.randint(0, 30))
        )
        
        # Add order items
        num_items = random.randint(1, 5)
        order_total = 0
        
        for _ in range(num_items):
            product = random.choice(all_products)
            quantity = random.randint(1, 3)
            unit_price = product.price
            total_price = unit_price * quantity
            order_total += total_price
            
            order_item = OrderItem(
                product_id=product.id,
                quantity=quantity,
                unit_price=unit_price,
                total_price=total_price
            )
            order.order_items.append(order_item)
        
        order.total_amount = order_total
        db.session.add(order)
    
    # Create sample purchase orders
    for i in range(15):  # Create 15 sample purchase orders
        supplier = random.choice(suppliers)
        po = PurchaseOrder(
            po_number=f'PO{2000 + i}',
            supplier_id=supplier.id,
            admin_id=admin.id,
            total_amount=0,
            status=random.choice(['pending', 'received']),
            order_date=datetime.utcnow() - timedelta(days=random.randint(0, 60)),
            expected_date=datetime.utcnow() + timedelta(days=random.randint(1, 14))
        )
        
        # Add purchase order items
        supplier_products = [p for p in all_products if p.supplier_id == supplier.id]
        if supplier_products:
            num_items = random.randint(1, min(3, len(supplier_products)))
            po_total = 0
            
            for _ in range(num_items):
                product = random.choice(supplier_products)
                quantity = random.randint(10, 50)
                unit_cost = product.cost_price
                total_cost = unit_cost * quantity
                po_total += total_cost
                
                po_item = PurchaseOrderItem(
                    product_id=product.id,
                    quantity_ordered=quantity,
                    quantity_received=quantity if po.status == 'received' else 0,
                    unit_cost=unit_cost,
                    total_cost=total_cost
                )
                po.purchase_order_items.append(po_item)
            
            po.total_amount = po_total
            db.session.add(po)
    
    db.session.commit()
    print("Database seeded successfully!")
