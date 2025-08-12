# Overview

This is a comprehensive Flask-based Supermarket Point of Sale (POS) System designed for modern retail operations. The application provides a complete solution for inventory management, order processing, and user role management with separate interfaces for administrators, staff, and customers. It features real-time inventory tracking, purchase order management, supplier integration, and a complete checkout system.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Backend Framework
- **Flask**: Main web framework with Blueprint-based modular architecture
- **SQLAlchemy**: ORM for database operations with declarative models
- **Flask-Login**: User session management and authentication
- **Flask-WTF**: Form handling and CSRF protection

## Authentication & Authorization
- Role-based access control with three user types: admin, staff, customer
- Decorator-based route protection (@admin_required, @staff_required, @customer_required)
- Password hashing using Werkzeug security utilities
- Session-based authentication with Flask-Login

## Database Design
- Relational database structure with SQLAlchemy models
- Core entities: User, Product, Category, Supplier, Order, OrderItem, PurchaseOrder, PurchaseOrderItem
- Foreign key relationships maintaining data integrity
- Support for SQLite (default) with PostgreSQL compatibility

## Frontend Architecture
- Server-side rendered templates using Jinja2
- Bootstrap-based responsive UI with dark theme
- JavaScript modules for interactive features (POS system, shopping cart)
- AJAX-enabled product search and cart management

## Application Modules
- **Auth Module**: Login/logout functionality with role-based redirects
- **Admin Module**: Complete system administration, user management, inventory control, supplier management
- **Staff Module**: POS operations, read-only inventory access, order processing
- **Customer Module**: Product browsing, shopping cart, order placement
- **POS Module**: Real-time product search, cart management, transaction processing

## Business Logic
- Inventory management with stock level tracking and low-stock alerts
- Purchase order system for supplier management
- Multi-payment method support (cash, card, digital)
- Receipt generation with PDF export capabilities
- Order tracking and management

## Data Management
- Form validation using WTForms with custom validators
- Session-based shopping cart for customer orders
- Pagination for large data sets
- Search functionality across products and users

# External Dependencies

## Core Framework Dependencies
- **Flask**: Web application framework
- **SQLAlchemy**: Database ORM and migrations
- **Flask-Login**: User authentication management
- **Flask-WTF**: Form handling and validation
- **WTForms**: Form creation and validation

## Frontend Libraries
- **Bootstrap**: UI framework for responsive design
- **Font Awesome**: Icon library for user interface
- **Custom CSS**: Application-specific styling

## Utility Libraries
- **ReportLab**: PDF generation for receipts and reports
- **Werkzeug**: WSGI utilities and security functions

## Database
- **SQLite**: Default development database
- **PostgreSQL**: Production database option (configurable via DATABASE_URL)

## Deployment Dependencies
- **ProxyFix**: WSGI middleware for proper header handling in production
- Environment variable configuration for database and session management