// Shopping Cart JavaScript for Customer Interface
class ShoppingCart {
    constructor() {
        this.initializeEventListeners();
        this.updateCartCounter();
    }
    
    initializeEventListeners() {
        // Add to cart forms
        document.querySelectorAll('form[action*="add-to-cart"]').forEach(form => {
            form.addEventListener('submit', (e) => {
                this.handleAddToCart(e);
            });
        });
        
        // Quantity updates in cart
        document.querySelectorAll('input[name="quantity"]').forEach(input => {
            input.addEventListener('change', (e) => {
                this.handleQuantityChange(e);
            });
        });
        
        // Remove item confirmation
        document.querySelectorAll('a[href*="remove-from-cart"]').forEach(link => {
            link.addEventListener('click', (e) => {
                if (!confirm('Remove this item from your cart?')) {
                    e.preventDefault();
                }
            });
        });
    }
    
    handleAddToCart(event) {
        const form = event.target;
        const submitBtn = form.querySelector('button[type="submit"]');
        const productName = form.closest('.card').querySelector('.card-title').textContent;
        
        // Add loading state
        if (submitBtn) {
            const originalHTML = submitBtn.innerHTML;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
            submitBtn.disabled = true;
            
            // Restore button after form submission
            setTimeout(() => {
                submitBtn.innerHTML = originalHTML;
                submitBtn.disabled = false;
            }, 1000);
        }
        
        // Show success message (this will be replaced by server flash message)
        this.showToast(`${productName} added to cart!`, 'success');
        
        // Update cart counter (optimistic update)
        setTimeout(() => {
            this.updateCartCounter();
        }, 500);
    }
    
    handleQuantityChange(event) {
        const input = event.target;
        const quantity = parseInt(input.value);
        const maxStock = parseInt(input.max);
        
        if (quantity > maxStock) {
            input.value = maxStock;
            this.showToast(`Maximum available quantity is ${maxStock}`, 'warning');
        } else if (quantity < 1) {
            input.value = 1;
        }
        
        // Auto-submit the form after a short delay
        clearTimeout(this.quantityTimeout);
        this.quantityTimeout = setTimeout(() => {
            input.closest('form').submit();
        }, 1000);
    }
    
    updateCartCounter() {
        // This would typically fetch cart data from the server
        // For now, we'll use the cart count from the navigation
        const cartBadges = document.querySelectorAll('.navbar .badge');
        cartBadges.forEach(badge => {
            badge.classList.add('cart-counter');
        });
    }
    
    showToast(message, type = 'info') {
        // Create a Bootstrap toast
        const toastHTML = `
            <div class="toast align-items-center text-bg-${type} border-0" role="alert" aria-live="assertive" aria-atomic="true">
                <div class="d-flex">
                    <div class="toast-body">
                        <i class="fas fa-${type === 'success' ? 'check' : type === 'warning' ? 'exclamation-triangle' : 'info-circle'} me-2"></i>
                        ${message}
                    </div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
                </div>
            </div>
        `;
        
        // Create toast container if it doesn't exist
        let toastContainer = document.querySelector('.toast-container');
        if (!toastContainer) {
            toastContainer = document.createElement('div');
            toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
            toastContainer.style.zIndex = '9999';
            document.body.appendChild(toastContainer);
        }
        
        // Add toast to container
        const toastElement = document.createElement('div');
        toastElement.innerHTML = toastHTML;
        toastContainer.appendChild(toastElement.firstElementChild);
        
        // Initialize and show toast
        const toast = new bootstrap.Toast(toastContainer.lastElementChild);
        toast.show();
        
        // Remove toast element after it's hidden
        toastContainer.lastElementChild.addEventListener('hidden.bs.toast', function() {
            this.remove();
        });
    }
}

// Product filter and search functionality
class ProductFilter {
    constructor() {
        this.initializeFilters();
    }
    
    initializeFilters() {
        // Search input auto-submit
        const searchInput = document.querySelector('input[name="search"]');
        if (searchInput) {
            let searchTimeout;
            searchInput.addEventListener('input', (e) => {
                clearTimeout(searchTimeout);
                searchTimeout = setTimeout(() => {
                    if (e.target.value.length >= 2 || e.target.value.length === 0) {
                        e.target.form.submit();
                    }
                }, 500);
            });
        }
        
        // Category filter auto-submit
        const categorySelect = document.querySelector('select[name="category"]');
        if (categorySelect) {
            categorySelect.addEventListener('change', (e) => {
                e.target.form.submit();
            });
        }
    }
}

// Checkout form enhancements
class CheckoutForm {
    constructor() {
        this.initializeCheckout();
    }
    
    initializeCheckout() {
        const checkoutForm = document.querySelector('form[method="POST"]');
        if (checkoutForm && window.location.pathname.includes('checkout')) {
            checkoutForm.addEventListener('submit', (e) => {
                this.handleCheckoutSubmit(e);
            });
        }
    }
    
    handleCheckoutSubmit(event) {
        const submitBtn = event.target.querySelector('button[type="submit"]');
        if (submitBtn) {
            submitBtn.classList.add('loading');
            submitBtn.disabled = true;
            
            // Add confirmation
            if (!confirm('Confirm your order and proceed with payment?')) {
                event.preventDefault();
                submitBtn.classList.remove('loading');
                submitBtn.disabled = false;
                return;
            }
            
            // Show processing message
            const originalText = submitBtn.textContent;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing Order...';
        }
    }
}

// Initialize cart functionality when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    new ShoppingCart();
    new ProductFilter();
    new CheckoutForm();
    
    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // Auto-hide alerts after 5 seconds
    document.querySelectorAll('.alert:not(.alert-permanent)').forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
    
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Form validation enhancements
    document.querySelectorAll('form').forEach(form => {
        form.addEventListener('submit', function(e) {
            const requiredFields = form.querySelectorAll('[required]');
            let isValid = true;
            
            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    field.classList.add('is-invalid');
                    isValid = false;
                } else {
                    field.classList.remove('is-invalid');
                }
            });
            
            if (!isValid) {
                e.preventDefault();
                // Focus on first invalid field
                const firstInvalid = form.querySelector('.is-invalid');
                if (firstInvalid) {
                    firstInvalid.focus();
                }
            }
        });
    });
});

// Utility functions
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

function debounce(func, wait) {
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

// Make functions globally available
window.ShoppingCart = ShoppingCart;
window.ProductFilter = ProductFilter;
window.CheckoutForm = CheckoutForm;
window.formatCurrency = formatCurrency;
window.debounce = debounce;
