/**
 * Main JavaScript for E-Commerce Website
 * Handles UI interactions, animations, and dynamic content
 */

document.addEventListener('DOMContentLoaded', function() {
    // Back to Top Button
    const backToTopButton = document.getElementById('backToTop');
    
    // Show/hide back to top button on scroll
    window.addEventListener('scroll', function() {
        if (window.pageYOffset > 300) {
            if (backToTopButton) backToTopButton.classList.add('show');
            const navbar = document.querySelector('.navbar');
            if (navbar) navbar.classList.add('scrolled');
        } else {
            if (backToTopButton) backToTopButton.classList.remove('show');
            if (window.pageYOffset === 0) {
                const navbar = document.querySelector('.navbar');
                if (navbar) navbar.classList.remove('scrolled');
            }
        }
    });

    // Smooth scroll to top
    if (backToTopButton) {
        backToTopButton.addEventListener('click', function(e) {
            e.preventDefault();
            window.scrollTo({
                top: 0,
                behavior: 'smooth'
            });
        });
    }

    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                window.scrollTo({
                    top: target.offsetTop - 80, // Account for fixed navbar
                    behavior: 'smooth'
                });
            }
        });
    });

    // Add active class to current nav link
    const currentLocation = location.href;
    const menuItems = document.querySelectorAll('.nav-link');
    menuItems.forEach(menuItem => {
        if (menuItem.href === currentLocation) {
            menuItem.classList.add('active');
        }
    });

    // Handle quantity input validation
    document.querySelectorAll('input[type="number"]').forEach(input => {
        input.addEventListener('input', function() {
            if (this.value < 1) this.value = 1;
            if (this.value > 100) this.value = 100;
        });
    });

    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(tooltipTriggerEl => new bootstrap.Tooltip(tooltipTriggerEl));

    // Initialize popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(popoverTriggerEl => new bootstrap.Popover(popoverTriggerEl));

    // Add to cart animation and functionality
    document.querySelectorAll('.add-to-cart').forEach(button => {
        button.addEventListener('click', async function(e) {
            e.preventDefault();
            const productId = this.dataset.productId;
            const maxQuantity = parseInt(this.dataset.maxQuantity) || 0;
            const quantityInput = this.closest('.d-flex')?.querySelector('.quantity-input');
            let quantity = quantityInput ? parseInt(quantityInput.value) : 1;
            
            // Validate quantity
            if (maxQuantity === 0) {
                showToast('This product is out of stock', 'error');
                return;
            }
            
            if (quantity > maxQuantity) {
                showToast(`Only ${maxQuantity} item${maxQuantity > 1 ? 's' : ''} available in stock`, 'warning');
                if (quantityInput) {
                    quantityInput.value = maxQuantity;
                    quantity = maxQuantity;
                }
                return;
            }
            
            try {
                const added = await addToCart(productId, quantity);
                if (added) {
                    const cartCount = document.querySelector('.cart-count');
                    if (cartCount) {
                        const currentCount = parseInt(cartCount.textContent || '0');
                        updateCartCount(currentCount + 1);
                    }
                    showToast('Item added to cart!', 'success');
                }
            } catch (error) {
                console.error('Error adding to cart:', error);
                showToast(error.message || 'Failed to add item to cart', 'error');
            }
        });
    });
});

// Toast notifications
function showToast(message, type = 'info') {
    const toastContainer = document.getElementById('toast-container') || createToastContainer();
    const toastId = 'toast-' + Date.now();
    
    const toast = document.createElement('div');
    toast.id = toastId;
    toast.className = `toast show align-items-center text-white bg-${type} border-0`;
    toast.setAttribute('role', 'alert');
    toast.setAttribute('aria-live', 'assertive');
    toast.setAttribute('aria-atomic', 'true');
    
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                <i class="fas ${type === 'success' ? 'fa-check-circle' : 'fa-exclamation-circle'} me-2"></i>
                ${message}
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
        </div>`;
    
    toastContainer.appendChild(toast);
    
    // Initialize Bootstrap toast
    const bsToast = new bootstrap.Toast(toast, { autohide: true, delay: 3000 });
    bsToast.show();
    
    // Remove toast after it's hidden
    toast.addEventListener('hidden.bs.toast', function() {
        toast.remove();
    });
}

function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'position-fixed bottom-0 end-0 p-3';
    container.style.zIndex = '1100';
    document.body.appendChild(container);
    return container;
}

// Update cart count in the navbar
function updateCartCount(count) {
    const cartBadge = document.querySelector('.cart-count');
    if (cartBadge) {
        cartBadge.textContent = count;
        cartBadge.style.display = count > 0 ? 'flex' : 'none';
    }
}

// Add to cart function
async function addToCart(productId, quantity = 1) {
    try {
        // Get the URL pattern and replace the placeholder with the actual product ID
        const urlPattern = document.querySelector('[data-add-to-cart-pattern]').dataset.addToCartPattern;
        const url = urlPattern.replace('0', productId);
        
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-CSRFToken': getCookie('csrftoken'),
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: new URLSearchParams({
                'product_id': productId,
                'quantity': quantity
            })
        });

        const data = await response.json();
        return data.success || false;
    } catch (error) {
        console.error('Error adding to cart:', error);
        return false;
    }
}

// Helper function to get CSRF token
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Handle quantity input validation
document.querySelectorAll('input[type="number"]').forEach(input => {
    input.addEventListener('change', function() {
        const max = parseInt(this.getAttribute('max')) || 99;
        const min = parseInt(this.getAttribute('min')) || 1;
        let value = parseInt(this.value);
        
        if (isNaN(value)) value = min;
        if (value > max) value = max;
        if (value < min) value = min;
        
        this.value = value;
    });
});

// Add fade-in animation to elements with the animate-fade-in class
document.addEventListener('DOMContentLoaded', () => {
    const animatedElements = document.querySelectorAll('.animate-fade-in');
    animatedElements.forEach((element, index) => {
        element.style.animationDelay = `${index * 0.1}s`;
    });
});
