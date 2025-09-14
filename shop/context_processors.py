from django.utils import timezone
from .models import Cart, CartItem

def cart_processor(request):
    """
    Context processor that makes the cart available to all templates.
    Handles both authenticated users and guests, and merges carts when necessary.
    """
    cart = None
    
    if not hasattr(request, 'user') or not hasattr(request, 'session'):
        return {'cart': None}
    
    try:
        # Ensure we have a session key for guests
        if not request.session.session_key:
            request.session.create()
        
        # Get or create the appropriate cart
        if request.user.is_authenticated:
            # For authenticated users, get or create their cart
            cart, _ = Cart.objects.get_or_create(
                user=request.user,
                defaults={'created_at': timezone.now()}
            )
            
            # Check for guest cart in session and merge if exists
            if request.session.session_key:
                guest_cart = Cart.objects.filter(
                    session_key=request.session.session_key,
                    user__isnull=True
                ).first()
                
                if guest_cart and guest_cart != cart:
                    # Merge guest cart items into user's cart
                    for item in guest_cart.items.all():
                        cart_item, created = CartItem.objects.get_or_create(
                            cart=cart,
                            product=item.product,
                            defaults={'quantity': item.quantity}
                        )
                        if not created:
                            cart_item.quantity += item.quantity
                            cart_item.save()
                    
                    # Delete the guest cart after merging
                    guest_cart.delete()
                    
        else:
            # For guest users, get or create a cart using session key
            cart, _ = Cart.objects.get_or_create(
                session_key=request.session.session_key,
                user=None,
                defaults={'created_at': timezone.now()}
            )
        
        # Store cart ID in session for quick lookups
        if cart:
            request.session['cart_id'] = cart.id
            
    except Exception as e:
        # Log the error but don't break the site
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error in cart_processor: {str(e)}")
        
        # Create a minimal cart object with required attributes for templates
        class SimpleCart:
            items_count = 0
            total_price = 0
            items = []
            
        cart = SimpleCart()
    
    # Add cart to the request object for easy access in views
    request.cart = cart
    
    # Return the cart in the context for templates
    return {'cart': cart}
