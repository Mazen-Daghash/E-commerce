// Cart functionality
$(document).ready(function() {
    // Global flag to prevent multiple submissions
    let isSubmitting = false;

    // Function to format price
    function formatPrice(price) {
        return new Intl.NumberFormat('en-US', { style: 'decimal' }).format(price);
    }
    
    // Function to update cart summary
    function updateCartSummary(data) {
        if (data.cart_total !== undefined) {
            $('.cart-total').text('$' + formatPrice(data.cart_total));
            // Animate the cart total update
            $('.cart-total').addClass('text-success').delay(1000).queue(function(next) {
                $(this).removeClass('text-success');
                next();
            });
        }
        if (data.cart_count !== undefined) {
            // Animate the cart count update
            $('.cart-count, .cart-count-badge')
                .fadeOut(100, function() {
                    $(this).text(data.cart_count).fadeIn(100);
                });
        }
    }
    
    // Function to show toast (uses global showToast if available, falls back to console)
    function showCartToast(type, message, title) {
        if (typeof window.showToast === 'function') {
            window.showToast(type, message, title);
        } else {
            console.log(`${type.toUpperCase()}: ${title} - ${message}`);
            // Fallback to alert if needed
            if (type === 'error') {
                alert(`Error: ${message}`);
            }
        }
    }
    
    // Function to disable/enable forms
    function setFormsDisabled(disabled) {
        $('.update-cart-form, .remove-item-form, .update-cart-btn, .quantity-input')
            .prop('disabled', disabled);
    }
    
    // Function to handle form submission
    function handleFormSubmit(event) {
        event.preventDefault();
        event.stopPropagation();
        
        if (isSubmitting) {
            console.log('Already submitting, ignoring...');
            return false;
        }
        
        isSubmitting = true;
        const form = event.target;
        const isRemove = $(form).hasClass('remove-item-form');
        
        // Show loading state
        const $submitBtn = $(form).find('button[type="submit"]');
        const originalBtnHtml = $submitBtn.html();
        $submitBtn.html('<span class="spinner-border spinner-border-sm me-1" role="status" aria-hidden="true"></span> Processing...')
                 .prop('disabled', true);

        // Disable all forms while processing
        setFormsDisabled(true);
        
        // Show loading toast for better UX
        showCartToast('info', isRemove ? 'Removing item...' : 'Updating cart...', 'Please wait');
        
        // Get form data
        const formData = new FormData(form);
        
        // Add CSRF token
        const csrfToken = $('input[name="csrfmiddlewaretoken"]').val();
        formData.append('csrfmiddlewaretoken', csrfToken);
        
        // Make the AJAX request
        console.log('Sending AJAX request to:', form.action, 'Method:', form.method, 'Data:', formData);
        
        // Convert FormData to a plain object for logging
        const formDataObj = {};
        formData.forEach((value, key) => {
            formDataObj[key] = value;
        });
        console.log('Form data:', formDataObj);
        
        $.ajax({
            url: form.action,
            type: form.method,
            data: formData,
            processData: false,
            contentType: false,
            dataType: 'json',  // Explicitly expect JSON response
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                'Accept': 'application/json'  // Explicitly request JSON
            },
            success: function(response, status, xhr) {
                console.log('AJAX success - Status:', xhr.status, 'Response:', response);
                
                // Handle 204 No Content response
                if (xhr.status === 204) {
                    console.log('Received 204 No Content - updating UI manually');
                    
                    const $form = $(form);
                    const $itemRow = $form.closest('.cart-item');
                    const isRemove = $form.hasClass('remove-item-form');
                    
                    if (isRemove) {
                        // Handle item removal
                        $itemRow.fadeOut(300, function() {
                            $(this).remove();
                            updateCartSummaryAfterChange();
                            
                            // If no more items, reload the page
                            if ($('.cart-item').length === 0) {
                                window.location.reload();
                            }
                        });
                    } else {
                        // Handle quantity update
                        const quantity = $form.find('input[name="quantity"]').val();
                        const price = parseFloat($itemRow.find('.product-price').text().replace(/[^0-9.-]+/g, ""));
                        const newTotal = (price * quantity).toFixed(2);
                        
                        // Update the item total
                        $itemRow.find('.item-total').text('$' + newTotal);
                        
                        // Update the cart summary
                        updateCartSummaryAfterChange();
                    }
                    
                    // Show success message
                    showToast('success', isRemove ? 'Item removed from cart' : 'Cart updated successfully');
                    return;
                }
                
                // Function to update cart summary after changes
                function updateCartSummaryAfterChange() {
                    let subtotal = 0;
                    let itemCount = 0;
                    
                    // Calculate new subtotal and item count
                    $('.cart-item').each(function() {
                        const $row = $(this);
                        const quantity = parseInt($row.find('.quantity-input').val()) || 0;
                        const price = parseFloat($row.find('.product-price').text().replace(/[^0-9.-]+/g, "")) || 0;
                        const itemTotal = price * quantity;
                        subtotal += itemTotal;
                        itemCount += quantity;
                        
                        // Update the item total in the row
                        $row.find('.item-total').text('$' + itemTotal.toFixed(2));
                    });
                    
                    // Update the order summary section
                    const $summary = $('.cart-summary');
                    
                    // Update subtotal in the order summary
                    $summary.find('.summary-row:first-child span:last-child').text('$' + subtotal.toFixed(2));
                    
                    // Update total in the order summary
                    $summary.find('.summary-row.total span:last-child').text('$' + subtotal.toFixed(2));
                    
                    // Update item count in the summary
                    const itemText = itemCount === 1 ? 'item' : 'items';
                    $summary.find('.summary-row:first-child span:first').text(
                        `Subtotal (${itemCount} ${itemText})`
                    );
                    
                    // Update cart count in the header
                    $('.cart-count, .cart-count-badge').text(itemCount);
                    
                    console.log('Cart summary updated - Subtotal:', subtotal, 'Items:', itemCount);
                }
                
                // Handle JSON response
                try {
                    // If response is a string, try to parse it as JSON
                    if (typeof response === 'string') {
                        response = JSON.parse(response);
                    }
                    
                    // If we have a valid response
                    if (response && (response.success || response.redirect)) {
                        if (response.redirect) {
                            // If the server wants us to redirect
                            window.location.href = response.redirect;
                            return;
                        }
                        
                        // Update the UI based on the response
                        if (response.cart_total !== undefined || response.cart_count !== undefined) {
                            updateCartSummary(response);
                        }
                        
                        if (isRemove || (response.item_removed && !response.success)) {
                            // Remove the item row
                            const $itemRow = $(form).closest('.cart-item');
                            $itemRow.fadeOut(300, function() {
                                $(this).remove();
                                
                                // If no more items, reload the page
                                if ($('.cart-item').length === 0) {
                                    window.location.reload();
                                }
                            });
                        } else if (response.item_total !== undefined) {
                            // Update the item total
                            const $itemRow = $(form).closest('.cart-item');
                            $itemRow.find('.item-total').text('$' + formatPrice(response.item_total));
                        }
                        
                        // Show success message
                        if (response.message) {
                            showCartToast('success', response.message, 'Success');
                        } else if (isRemove) {
                            showCartToast('success', 'Item removed from cart', 'Success');
                        } else {
                            showCartToast('success', 'Cart updated successfully', 'Success');
                        }
                    } else {
                        // Show error message from response or default
                        const errorMsg = (response && response.message) || 'An unexpected error occurred';
                        showCartToast('danger', errorMsg);
                        console.error('Unexpected response format:', response);
                    }
                } catch (e) {
                    console.error('Error processing response:', e, 'Response:', response);
                    showCartToast('danger', 'Error processing the response. Please try again.');
                }
            },
            error: function(xhr, status, error) {
                console.error('AJAX error:', error);
                
                // Show error message
                let errorMsg = 'An error occurred while updating your cart. Please try again.';
                try {
                    const response = JSON.parse(xhr.responseText);
                    if (response.error) {
                        errorMsg = response.error;
                    } else if (response.message) {
                        errorMsg = response.message;
                    }
                } catch (e) {
                    console.error('Error parsing error response:', e);
                }
                
                showCartToast('error', errorMsg, 'Error');
                
                // Revert quantity input to original value if it exists
                const $input = $(form).find('.quantity-input');
                if ($input.length) {
                    $input.val($input.data('original-value'));
                }
                
                // Add error class to highlight the issue
                $(form).addClass('border border-danger');
                setTimeout(() => {
                    $(form).removeClass('border border-danger');
                }, 3000);
            },
            complete: function() {
                // Reset button state and enable forms
                $submitBtn.html(originalBtnHtml).prop('disabled', false);
                setFormsDisabled(false);
                isSubmitting = false;
            }
        });
        
        return false;
    }
    
    // Store original quantity values
    $('.quantity-input').each(function() {
        $(this).data('original-value', $(this).val());
    });
    
    // Handle form submissions
    $(document).on('submit', 'form.update-cart-form, form.remove-item-form', function(e) {
        e.preventDefault();
        const form = this; // This is the actual form DOM element
        const isRemove = $(form).hasClass('remove-item-form');
        
        // Show confirmation for remove action
        if (isRemove && !confirm('Are you sure you want to remove this item from your cart?')) {
            return false;
        }
        
        handleFormSubmit(e);
    });
    
    // Also handle button clicks to ensure the form is submitted
    $(document).on('click', 'button[type="submit"]', function(e) {
        e.preventDefault();
        const form = $(this).closest('form');
        if (form.length) {
            form.trigger('submit');
        }
    });
    
    // Update all button
    $('.update-cart-btn').on('click', function(e) {
        e.preventDefault();
        
        if (isSubmitting) return;
        
        // Submit all update forms
        $('form.update-cart-form').each(function() {
            $(this).find('button[type="submit"]').trigger('click');
        });
    });
    
    console.log('Cart script initialized');
});
