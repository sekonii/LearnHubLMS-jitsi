
// POS System JavaScript
class POSSystem {
    constructor() {
        this.cart = [];
        this.selectedCustomer = null;
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.updateCartDisplay();
    }

    setupEventListeners() {
        // Product search
        const searchInput = document.getElementById('productSearch');
        if (searchInput) {
            searchInput.addEventListener('input', this.debounce(this.searchProducts.bind(this), 300));
        }

        // Customer search
        const customerInput = document.getElementById('customerName');
        if (customerInput) {
            customerInput.addEventListener('input', this.debounce(this.searchCustomers.bind(this), 300));
        }

        // Process sale button
        const processSaleBtn = document.getElementById('processSale');
        if (processSaleBtn) {
            processSaleBtn.addEventListener('click', this.processSale.bind(this));
        }
    }

    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }

    async searchProducts(event) {
        const query = event.target.value.trim();
        const resultsContainer = document.getElementById('searchResults');
        
        if (query.length < 2) {
            resultsContainer.innerHTML = '';
            return;
        }

        try {
            const response = await fetch(`/pos/search-product?q=${encodeURIComponent(query)}`);
            const products = await response.json();
            this.displaySearchResults(products, resultsContainer);
        } catch (error) {
            console.error('Product search error:', error);
        }
    }

    displaySearchResults(products, container) {
        if (products.length === 0) {
            container.innerHTML = '<div class="list-group-item">No products found</div>';
            return;
        }

        const html = products.map(product => `
            <div class="list-group-item list-group-item-action search-result-item" 
                 data-product='${JSON.stringify(product)}'>
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <h6 class="mb-1">${product.name}</h6>
                        <small class="text-muted">SKU: ${product.sku} | Stock: ${product.stock}</small>
                    </div>
                    <span class="badge bg-primary">₦${product.price.toFixed(2)}</span>
                </div>
            </div>
        `).join('');

        container.innerHTML = html;

        // Add click listeners to search results
        container.querySelectorAll('.search-result-item').forEach(item => {
            item.addEventListener('click', () => {
                const product = JSON.parse(item.dataset.product);
                this.addToCart(product);
                document.getElementById('productSearch').value = '';
                container.innerHTML = '';
            });
        });
    }

    async searchCustomers(event) {
        const query = event.target.value.trim();
        const resultsContainer = document.getElementById('customerResults');
        
        if (query.length < 2) {
            resultsContainer.innerHTML = '';
            return;
        }

        try {
            const response = await fetch(`/pos/search-customer?q=${encodeURIComponent(query)}`);
            const customers = await response.json();
            this.displayCustomerResults(customers, resultsContainer);
        } catch (error) {
            console.error('Customer search error:', error);
        }
    }

    displayCustomerResults(customers, container) {
        if (customers.length === 0) {
            container.innerHTML = '<div class="list-group-item">No customers found</div>';
            return;
        }

        const html = customers.map(customer => `
            <div class="list-group-item list-group-item-action customer-result-item" 
                 data-customer='${JSON.stringify(customer)}'>
                <div>
                    <h6 class="mb-1">${customer.name}</h6>
                    <small class="text-muted">${customer.email}</small>
                </div>
            </div>
        `).join('');

        container.innerHTML = html;

        // Add click listeners to customer results
        container.querySelectorAll('.customer-result-item').forEach(item => {
            item.addEventListener('click', () => {
                const customer = JSON.parse(item.dataset.customer);
                this.selectCustomer(customer);
                container.innerHTML = '';
            });
        });
    }

    selectCustomer(customer) {
        this.selectedCustomer = customer;
        document.getElementById('customerName').value = customer.name;
        
        const selectedContainer = document.getElementById('selectedCustomer');
        selectedContainer.innerHTML = `
            <div class="alert alert-info">
                <small><strong>Selected:</strong> ${customer.name} (${customer.email})</small>
            </div>
        `;
    }

    addToCart(product) {
        const existingItem = this.cart.find(item => item.id === product.id);
        
        if (existingItem) {
            if (existingItem.quantity < product.stock) {
                existingItem.quantity++;
            } else {
                alert('Not enough stock available');
                return;
            }
        } else {
            this.cart.push({
                id: product.id,
                name: product.name,
                price: product.price,
                quantity: 1,
                stock: product.stock
            });
        }
        
        this.updateCartDisplay();
    }

    removeFromCart(productId) {
        this.cart = this.cart.filter(item => item.id !== productId);
        this.updateCartDisplay();
    }

    updateQuantity(productId, newQuantity) {
        const item = this.cart.find(item => item.id === productId);
        if (item) {
            if (newQuantity > 0 && newQuantity <= item.stock) {
                item.quantity = newQuantity;
            } else if (newQuantity <= 0) {
                this.removeFromCart(productId);
            } else {
                alert('Not enough stock available');
                return;
            }
        }
        this.updateCartDisplay();
    }

    updateCartDisplay() {
        const cartContainer = document.getElementById('cartItems');
        const cartSummary = document.getElementById('cartSummary');
        const processSaleBtn = document.getElementById('processSale');
        
        if (this.cart.length === 0) {
            cartContainer.innerHTML = `
                <div class="text-center py-4 text-muted">
                    <i class="fas fa-shopping-cart fa-3x mb-3"></i>
                    <p>Cart is empty. Search and add products above.</p>
                </div>
            `;
            cartSummary.classList.add('d-none');
            processSaleBtn.disabled = true;
            return;
        }

        const cartHTML = this.cart.map(item => `
            <div class="cart-item">
                <div class="row align-items-center">
                    <div class="col-md-6">
                        <h6 class="mb-1">${item.name}</h6>
                        <small class="text-muted">₦${item.price.toFixed(2)} each</small>
                    </div>
                    <div class="col-md-3">
                        <div class="input-group input-group-sm">
                            <button class="btn btn-outline-secondary" type="button" 
                                    onclick="posSystem.updateQuantity(${item.id}, ${item.quantity - 1})">-</button>
                            <input type="number" class="form-control text-center" value="${item.quantity}" 
                                   onchange="posSystem.updateQuantity(${item.id}, parseInt(this.value))" min="1" max="${item.stock}">
                            <button class="btn btn-outline-secondary" type="button" 
                                    onclick="posSystem.updateQuantity(${item.id}, ${item.quantity + 1})">+</button>
                        </div>
                    </div>
                    <div class="col-md-2 text-end">
                        <strong>₦${(item.price * item.quantity).toFixed(2)}</strong>
                    </div>
                    <div class="col-md-1">
                        <button class="btn btn-sm btn-outline-danger" 
                                onclick="posSystem.removeFromCart(${item.id})">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
            </div>
        `).join('');

        cartContainer.innerHTML = cartHTML;

        // Update summary
        const totalItems = this.cart.reduce((sum, item) => sum + item.quantity, 0);
        const totalAmount = this.cart.reduce((sum, item) => sum + (item.price * item.quantity), 0);

        document.getElementById('totalItems').textContent = totalItems;
        document.getElementById('totalAmount').textContent = totalAmount.toFixed(2);
        document.getElementById('checkoutTotal').textContent = totalAmount.toFixed(2);

        cartSummary.classList.remove('d-none');
        processSaleBtn.disabled = false;
    }

    async processSale() {
        if (this.cart.length === 0) {
            alert('Cart is empty');
            return;
        }

        const customerName = document.getElementById('customerName').value.trim() || 'Walk-in Customer';
        const paymentMethod = document.getElementById('paymentMethod').value;

        const saleData = {
            items: this.cart.map(item => ({
                product_id: item.id,
                quantity: item.quantity,
                price: item.price
            })),
            customer_name: customerName,
            customer_id: this.selectedCustomer ? this.selectedCustomer.id : null,
            payment_method: paymentMethod
        };

        try {
            const response = await fetch('/pos/process-sale', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(saleData)
            });

            const result = await response.json();

            if (result.success) {
                // Show success modal
                document.getElementById('saleDetails').innerHTML = `
                    <h5>Sale #${result.order_id}</h5>
                    <p><strong>Customer:</strong> ${customerName}</p>
                    <p><strong>Total:</strong> ₦${result.total.toFixed(2)}</p>
                    <p><strong>Payment:</strong> ${paymentMethod}</p>
                `;
                
                document.getElementById('receiptLink').href = `/receipt/${result.order_id}`;
                
                const modal = new bootstrap.Modal(document.getElementById('successModal'));
                modal.show();

                // Clear cart
                this.clearCart();
                this.loadRecentTransactions();
            } else {
                alert('Error processing sale: ' + result.message);
            }
        } catch (error) {
            console.error('Sale processing error:', error);
            alert('Error processing sale. Please try again.');
        }
    }

    clearCart() {
        this.cart = [];
        this.selectedCustomer = null;
        document.getElementById('customerName').value = '';
        document.getElementById('selectedCustomer').innerHTML = '';
        this.updateCartDisplay();
    }

    async loadRecentTransactions() {
        try {
            const response = await fetch('/pos/recent-transactions');
            const transactions = await response.json();
            this.displayRecentTransactions(transactions);
        } catch (error) {
            console.error('Error loading recent transactions:', error);
        }
    }

    displayRecentTransactions(transactions) {
        const container = document.getElementById('recentTransactions');
        
        if (transactions.length === 0) {
            container.innerHTML = '<p class="text-muted mb-0">No recent transactions</p>';
            return;
        }

        const html = transactions.map(transaction => `
            <div class="mb-2 p-2 border rounded">
                <small class="text-muted">#${transaction.id}</small>
                <div class="d-flex justify-content-between">
                    <span>${transaction.customer_name}</span>
                    <strong>₦${transaction.total.toFixed(2)}</strong>
                </div>
            </div>
        `).join('');

        container.innerHTML = html;
    }
}

// Global functions for cart actions
function clearCart() {
    if (window.posSystem) {
        window.posSystem.clearCart();
    }
}

// Initialize POS system when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.posSystem = new POSSystem();
});
