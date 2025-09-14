document.addEventListener('DOMContentLoaded', function() {
    // Handle quantity changes in cart
    document.querySelectorAll('.quantity-input').forEach(input => {
        input.addEventListener('change', function() {
            const form = this.closest('form');
            if (form) {
                updateCartItem(form);
            }
        });
    });

    // Handle checkout form submission
    const checkoutForm = document.querySelector('.checkout-form');
    if (checkoutForm) {
        checkoutForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            // Get form data
            const formData = new FormData(this);
            
            // Add CSRF token
            formData.append('csrfmiddlewaretoken', getCookie('csrftoken'));
            
            // Show loading state
            const submitButton = this.querySelector('button[type="submit"]');
            const originalText = submitButton.innerHTML;
            submitButton.disabled = true;
            submitButton.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Processing...';
            
            fetch(this.action, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': getCookie('csrftoken')
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Show success message
                    showToast('success', data.message);
                    
                    // Redirect to order detail page
                    window.location.href = `/orders/${data.order_id}/`;
                } else {
                    // Show error message
                    showToast('error', data.message);
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showToast('error', 'An error occurred. Please try again.');
            })
            .finally(() => {
                // Reset button state
                submitButton.disabled = false;
                submitButton.innerHTML = originalText;
            });
        });
    }
    // Handle add to cart buttons
    document.querySelectorAll('.add-to-cart').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const productId = this.dataset.productId;
            const quantity = this.closest('form')?.querySelector('input[name="quantity"]')?.value || 1;
            
            addToCart(productId, quantity, this);
        });
    });

    // Function to update cart item quantity
    function updateCartItem(form) {
        const formData = new FormData(form);
        const url = form.action;
        const submitButton = form.querySelector('button[type="submit"]');
        const originalText = submitButton ? submitButton.innerHTML : '';
        
        // Show loading state
        if (submitButton) {
            submitButton.disabled = true;
            submitButton.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span>';
        }
        
        fetch(url, {
            method: 'POST',
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Update the cart item row
                const itemRow = form.closest('tr');
                if (itemRow) {
                    // Get product name for the message
                    const productName = itemRow.querySelector('.product-name')?.textContent?.trim() || 'Item';
                    const quantity = form.querySelector('input[name="quantity"]')?.value || 1;
                    
                    // Update item total price
                    const priceElement = itemRow.querySelector('.item-total');
                    if (priceElement) {
                        priceElement.textContent = `$${parseFloat(data.item_total).toFixed(2)}`;
                    }
                    
                    // Update cart summary
                    updateCartTotals(data);
                    
                    // Show success message with product name and quantity
                    if (quantity > 0) {
                        showToast('success', `Updated quantity to ${quantity} for ${productName}`, 'Cart Updated');
                    } else {
                        showToast('info', `${productName} has been removed from your cart`, 'Item Removed');
                        // Remove the row from the UI
                        itemRow.style.animation = 'fadeOut 0.3s forwards';
                        setTimeout(() => {
                            if (itemRow && itemRow.parentNode) {
                                itemRow.parentNode.removeChild(itemRow);
                            }
                        }, 300);
                    }
                }
            } else {
                // Revert the input value on error
                const quantityInput = form.querySelector('input[name="quantity"]');
                if (quantityInput && data.old_quantity) {
                    quantityInput.value = data.old_quantity;
                }
                showToast('error', data.message || 'Failed to update cart');
            }
        })
        .catch(error => {
            console.error('Error updating cart:', error);
            showToast('error', 'An error occurred while updating your cart');
        })
        .finally(() => {
            if (submitButton) {
                submitButton.disabled = false;
                submitButton.innerHTML = originalText || 'Update';
            }
        });
    }
    
    // Function to update cart totals in the summary
    function updateCartTotals(data) {
        // Update subtotal
        const subtotalElement = document.querySelector('.cart-subtotal');
        if (subtotalElement) {
            subtotalElement.textContent = `$${data.subtotal.toFixed(2)}`;
        }
        
        // Update total
        const totalElement = document.querySelector('.cart-total');
        if (totalElement) {
            totalElement.textContent = `$${data.total.toFixed(2)}`;
        }
        
        // Update cart count in navbar
        if (data.cart_items_count !== undefined) {
            updateCartCount(data.cart_items_count);
        }
    }
    
    // Function to add item to cart
    function addToCart(productId, quantity, button) {
        const url = `/add-to-cart/${productId}/`;
        const formData = new FormData();
        formData.append('quantity', quantity);
        formData.append('csrfmiddlewaretoken', getCookie('csrftoken'));
        
        // Show loading state
        const originalText = button.innerHTML;
        button.disabled = true;
        button.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Adding...';
        
        fetch(url, {
            method: 'POST',
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Update cart count
                updateCartCount(data.cart_items_count);
                
                // Get product name for the message
                const productName = button.closest('.product-detail')?.querySelector('h1')?.textContent?.trim() || 
                                  button.closest('.card')?.querySelector('.card-title')?.textContent?.trim() || 
                                  'Item';
                
                // Show success message with product name
                showToast('success', 
                    `${productName} has been added to your cart`,
                    'Added to Cart'
                );
                
                // If this is a product detail page, update the cart summary
                const cartSummary = document.querySelector('.cart-summary');
                if (cartSummary) {
                    updateCartSummary(data);
                }
                
                // Update cart icon with animation
                const cartIcon = document.querySelector('.cart-icon');
                if (cartIcon) {
                    cartIcon.classList.add('animate__animated', 'animate__tada');
                    setTimeout(() => {
                        cartIcon.classList.remove('animate__tada');
                    }, 1000);
                }
            } else {
                // Get product name for the error message
                const productName = button.closest('.product-detail')?.querySelector('h1')?.textContent?.trim() || 
                                  button.closest('.card')?.querySelector('.card-title')?.textContent?.trim() || 
                                  'Item';
                
                // Show more specific error message
                if (data.requires_auth) {
                    showToast('warning', 'Please sign in to add items to your cart', 'Sign In Required');
                    // Small delay before redirect to allow toast to be seen
                    setTimeout(() => {
                        window.location.href = `/login/?next=${encodeURIComponent(window.location.pathname)}`;
                    }, 1500);
                } else if (data.message && data.message.includes('stock')) {
                    showToast('error', `Sorry, ${productName} is out of stock`, 'Out of Stock');
                    
                    // Disable the add to cart button if out of stock
                    const addToCartBtn = button.closest('form')?.querySelector('button[type="submit"]');
                    if (addToCartBtn) {
                        addToCartBtn.disabled = true;
                        addToCartBtn.textContent = 'Out of Stock';
                        addToCartBtn.classList.add('btn-outline-secondary');
                        addToCartBtn.classList.remove('btn-primary');
                    }
                } else {
                    showToast('error', `Couldn't add ${productName} to cart: ${data.message || 'Please try again'}`, 'Error');
                }
            }
        })
        .catch(error => {
            console.error('Error:', error);
            showToast('error', 'An error occurred. Please try again.');
        })
        .finally(() => {
            // Reset button state
            button.disabled = false;
            button.innerHTML = originalText;
        });
    }
    
    // Update cart count in the navbar
    function updateCartCount(count) {
        const cartCount = document.getElementById('cart-count');
        if (cartCount) {
            cartCount.textContent = count;
        }
    }
    
    // Update cart summary on product detail page
    function updateCartSummary(data) {
        // Update cart summary section if it exists
        const cartSummary = document.querySelector('.cart-summary');
        if (cartSummary) {
            const subtotal = cartSummary.querySelector('.cart-subtotal');
            const total = cartSummary.querySelector('.cart-total');
            
            if (subtotal && data.subtotal) subtotal.textContent = `$${data.subtotal.toFixed(2)}`;
            if (total && data.total) total.textContent = `$${data.total.toFixed(2)}`;
        }
        
        // Update individual item total if element exists
        const itemTotalElement = document.getElementById('item-total');
        if (itemTotalElement && data.item_total) {
            itemTotalElement.textContent = `$${data.item_total.toFixed(2)}`;
        }
        
        // Update cart total if element exists
        const cartTotalElement = document.getElementById('cart-total');
        if (cartTotalElement && data.cart_total) {
            cartTotalElement.textContent = `$${data.cart_total.toFixed(2)}`;
        }
        
        // Update cart count in navbar if available
        if (data.cart_items_count !== undefined) {
            updateCartCount(data.cart_items_count);
        }
    }
    
    // Get CSRF token from cookies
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
    
    // Update cart summary on product detail page
    function updateCartSummary(data) {
        // Update item total if element exists
        const itemTotalElement = document.getElementById('item-total');
        if (itemTotalElement && data.item_total) {
            itemTotalElement.textContent = data.item_total;
        }
        
        // Update cart total if element exists
        const cartTotalElement = document.getElementById('cart-total');
        if (cartTotalElement && data.cart_total) {
            cartTotalElement.textContent = data.cart_total;
        }
    }
});
