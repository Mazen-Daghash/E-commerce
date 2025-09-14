from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
import logging
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView, DetailView, TemplateView, CreateView, UpdateView, DeleteView
from django.db.models import Q, Count, Avg, Value, CharField, Prefetch
from django.db.models.functions import Concat
from django.http import JsonResponse, HttpResponseRedirect, HttpResponse
from django.views.decorators.http import require_POST, require_http_methods, require_GET
from django.contrib import messages
from django.urls import reverse, reverse_lazy
from django.views.generic.edit import FormMixin
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import user_passes_test
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt, csrf_protect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

from .product_utils import get_primary_image

from .models import Product, Category, Order, OrderItem, Cart, CartItem, Review, ProductImageMapping
from .forms import ReviewForm

def home(request):
    """
    Home page view that displays categories, new arrivals, most bought, and on-sale products.
    """
    from django.utils import timezone
    from datetime import timedelta
    from django.db.models import Sum, F, Q
    
    # Debug: Print database status
    print("\n=== DEBUG: Database Status ===")
    print(f"Total Categories: {Category.objects.count()}")
    print(f"Total Products: {Product.objects.count()}")
    print("=========================\n")
    
    # Get all categories with at least one product
    categories = Category.objects.filter(products__isnull=False).distinct()
    
    # Get site settings or create default
    from .models import SiteSettings
    site_settings = SiteSettings.objects.first()
    if not site_settings:
        site_settings = SiteSettings.objects.create(new_arrivals_duration_days=30)
    
    # Calculate date threshold for new arrivals
    threshold_date = timezone.now() - timedelta(days=site_settings.new_arrivals_duration_days)
    
    # Get recently added products (last 30 days by default)
    recently_added = Product.objects.filter(
        is_active=True,
        date_added__gte=threshold_date,
        category__isnull=False
    ).order_by('-date_added')[:8]
    
    # Get most bought products (by order item quantity)
    most_bought = Product.objects.filter(
        is_active=True,
        orderitem__isnull=False
    ).annotate(
        total_ordered=Sum('orderitem__quantity')
    ).filter(
        total_ordered__gt=0
    ).order_by('-total_ordered')[:8]
    
    # Get products on sale (where compare_at_price > price)
    on_sale = Product.objects.filter(
        is_active=True,
        compare_at_price__isnull=False,
        compare_at_price__gt=0
    ).filter(
        compare_at_price__gt=F('price')
    ).order_by('-date_added')[:8]
    
    # If not enough on-sale products, include some random featured products
    if on_sale.count() < 4:
        from random import sample
        featured_ids = list(Product.objects.filter(
            is_active=True,
            is_featured=True
        ).values_list('id', flat=True))
        
        if featured_ids:
            # Get 4 random featured products
            random_featured_ids = sample(featured_ids, min(4, len(featured_ids)))
            additional_products = Product.objects.filter(
                id__in=random_featured_ids,
                is_active=True
            ).exclude(
                id__in=on_sale.values_list('id', flat=True)
            )
            on_sale = list(on_sale) + list(additional_products)
    
    # Debug: Print what we're sending to the template
    print("\n=== DEBUG: Template Context ===")
    print(f"Categories count: {categories.count()}")
    print(f"Recently added count: {recently_added.count()}")
    print(f"Most bought count: {most_bought.count()}")
    print(f"On sale count: {len(on_sale) if isinstance(on_sale, list) else on_sale.count()}")
    print("==========================\n")
    
    context = {
        'title': 'Home',
        'categories': categories,
        'recently_added': recently_added,
        'most_bought': most_bought,
        'on_sale': on_sale,
        'debug': {
            'categories_count': categories.count(),
            'recently_added_count': recently_added.count(),
            'most_bought_count': most_bought.count(),
            'on_sale_count': len(on_sale) if isinstance(on_sale, list) else on_sale.count(),
        }
    }
    return render(request, 'shop/home.html', context)

class ProductDetailView(FormMixin, DetailView):
    model = Product
    template_name = 'shop/product_detail.html'
    context_object_name = 'product'
    slug_url_kwarg = 'slug'
    form_class = ReviewForm
    
    def get_success_url(self):
        return reverse('shop:product-detail', kwargs={'slug': self.object.slug})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        product = self.get_object()
        
        # Get approved reviews with pagination
        reviews_list = product.reviews.filter(approved=True).order_by('-created_at')
        paginator = Paginator(reviews_list, 5)  # 5 reviews per page
        
        page = self.request.GET.get('page')
        try:
            reviews = paginator.page(page)
        except PageNotAnInteger:
            reviews = paginator.page(1)
        except EmptyPage:
            reviews = paginator.page(paginator.num_pages)
            
        # Get related products (same category, excluding current product)
        related_products = Product.objects.filter(
            category=product.category,
            is_active=True,
            category__isnull=False  # Ensure products have a category
        ).exclude(id=product.id)[:4]  # Limit to 4 related products
        
        # Calculate rating distribution for the progress bars
        rating_distribution = {}
        total_reviews = product.reviews.filter(approved=True).count()
        
        for rating in range(5, 0, -1):
            count = product.reviews.filter(rating=rating, approved=True).count()
            percentage = (count / total_reviews * 100) if total_reviews > 0 else 0
            rating_distribution[rating] = {
                'count': count,
                'percentage': round(percentage, 1)
            }
        
        # Add to context
        context.update({
            'reviews': reviews,
            'related_products': related_products,
            'rating_distribution': rating_distribution,
            'review_form': ReviewForm(
                user=self.request.user if self.request.user.is_authenticated else None,
                product=product
            ) if 'review_form' not in context else context['review_form'],
            'can_review': self.can_review()
        })
        return context
    
    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = self.get_form()
        
        if form.is_valid():
            return self.form_valid(form)
        else:
            return self.form_invalid(form)
    
    def form_valid(self, form):
        if not self.request.user.is_authenticated and not (form.cleaned_data.get('name') and form.cleaned_data.get('email')):
            form.add_error(None, 'Please provide your name and email or log in to submit a review.')
            return self.form_invalid(form)
            
        review = form.save(commit=False)
        review.product = self.get_object()
        
        if self.request.user.is_authenticated:
            review.user = self.request.user
            review.name = f"{self.request.user.first_name} {self.request.user.last_name}".strip() or self.request.user.username
            review.email = self.request.user.email
            review.approved = True  # Auto-approve for logged-in users
        
        review.save()
        messages.success(self.request, 'Thank you for your review! It has been submitted for approval.')
        
        # Handle AJAX request
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': 'Thank you for your review!',
                'review': {
                    'name': review.name,
                    'rating': review.get_rating_display(),
                    'comment': review.comment,
                    'created_at': review.created_at.strftime('%B %d, %Y'),
                }
            })
            
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Please correct the errors below.')
        
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'errors': form.errors
            }, status=400)
            
        return self.render_to_response(self.get_context_data(form=form))
    
    def can_review(self):
        """Check if the current user can review this product"""
        user = self.request.user
        product = self.get_object()
        
        if not user.is_authenticated:
            return True  # Guests can review too
            
        # Check if user has purchased this product
        has_purchased = OrderItem.objects.filter(
            order__user=user,
            product=product
        ).exists()
        
        # Check if user has already reviewed this product
        has_reviewed = Review.objects.filter(
            product=product,
            user=user
        ).exists()
        
        return has_purchased and not has_reviewed
    slug_field = 'slug'

@require_http_methods(["GET"])
def product_autocomplete(request):
    query = request.GET.get('q', '')
    products = Product.objects.filter(name__icontains=query)[:8]
    results = [
        {
            'id': p.id,
            'name': p.name,
            'url': reverse('shop:product-detail', kwargs={'slug': p.slug})
        } for p in products
    ]
    return JsonResponse(results, safe=False)


def about(request):
    return render(request, 'shop/about.html', {'title': 'About'})

def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        # Here you can add code to handle the tech support ticket
        # For example, create a support ticket in your database:
        # SupportTicket.objects.create(
        #     name=name,
        #     email=email,
        #     subject=subject,
        #     message=message,
        #     status='open'
        # )
        
        # Or send an email notification:
        # from django.core.mail import send_mail
        # send_mail(
        #     f'[Support Ticket] {subject}',
        #     f'From: {name} <{email}>\n\n{message}',
        #     'support@yourdomain.com',
        #     ['support@yourdomain.com'],
        #     fail_silently=False,
        # )
        
        messages.success(request, 'Your support ticket has been submitted! Our tech team will get back to you shortly.')
        return redirect('shop:contact')
    
    return render(request, 'shop/contact.html', {
        'title': 'Tech Support',
        'page_description': 'Get help with our products and services',
    })

def terms(request):
    """Terms of Service page"""
    return render(request, 'shop/terms.html', {
        'title': 'Terms of Service',
        'page_description': 'Our terms and conditions for using the service'
    })

def privacy(request):
    """Privacy Policy page"""
    return render(request, 'shop/privacy.html', {
        'title': 'Privacy Policy',
        'page_description': 'How we handle your personal information'
    })

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

@require_http_methods(["POST"])
def add_to_cart(request, product_id):
    """
    Add a product to the cart. Works for both authenticated and guest users.
    """
    try:
        # Get product and validate quantity
        product = get_object_or_404(Product, id=product_id)
        quantity = int(request.POST.get('quantity', 1))
        
        if quantity < 1:
            return JsonResponse({
                'success': False,
                'message': 'Quantity must be at least 1',
                'login_required': False
            }, status=400)
            
        # Check stock
        if product.stock < quantity:
            return JsonResponse({
                'success': False,
                'message': f'Only {product.stock} available in stock',
                'max_quantity': product.stock,
                'login_required': False
            }, status=400)
        
        # Get or create cart based on user authentication
        if request.user.is_authenticated:
            # For authenticated users
            cart, created = Cart.objects.get_or_create(user=request.user)
        else:
            # For guest users, use session key
            if not request.session.session_key:
                request.session.create()
            session_key = request.session.session_key
            
            # Try to get existing guest cart or create a new one
            cart, created = Cart.objects.get_or_create(
                session_key=session_key,
                user=None,
                defaults={'session_key': session_key}
            )
            
            # Save cart ID in session for guest users
            request.session['cart_id'] = str(cart.id)
        
        # Check if item already in cart
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity}
        )
        
        if not created:
            # Update quantity if item already in cart
            cart_item.quantity += quantity
            cart_item.save()
        
        # Get updated cart count
        cart_count = cart.items.aggregate(total=Sum('quantity'))['total'] or 0
        
        return JsonResponse({
            'success': True,
            'message': f'{product.name} added to cart!',
            'cart_count': cart_count,
            'item_count': cart_item.quantity,
            'item_total': float(cart_item.total_price())
        })
        
    except Exception as e:
        import logging
        import traceback
        logger = logging.getLogger(__name__)
        error_msg = f"Error adding to cart: {str(e)}\n{traceback.format_exc()}"
        logger.error(error_msg)
        return JsonResponse({
            'success': False,
            'message': 'An error occurred while adding to cart',
            'error': str(e)
        }, status=500)

@require_http_methods(["POST"])
def remove_from_cart(request, item_id):
    """
    Remove an item from the cart. Works for both authenticated and guest users.
    """
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    
    try:
        # Get the appropriate cart based on authentication
        if request.user.is_authenticated:
            cart = Cart.objects.get(user=request.user)
        else:
            if not request.session.session_key:
                response = JsonResponse(
                    {'success': False, 'message': 'No active session'}, 
                    status=400
                )
                return response if not is_ajax else HttpResponse(status=204)
                
            try:
                cart = Cart.objects.get(
                    session_key=request.session.session_key,
                    user=None  # Only get guest carts
                )
            except Cart.DoesNotExist:
                response = JsonResponse(
                    {'success': False, 'message': 'Cart not found'}, 
                    status=404
                )
                return response if not is_ajax else HttpResponse(status=204)
        
        # Get and delete the cart item
        cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
        product_name = cart_item.product.name
        cart_item.delete()
        
        # Update cart timestamps
        cart.save(update_fields=['updated_at'])
        
        # Get updated cart count and total
        cart_items = cart.items.select_related('product').all()
        cart_count = sum(item.quantity for item in cart_items)
        cart_total = sum(item.product.price * item.quantity for item in cart_items)
        
        # Return success response
        response = JsonResponse({
            'success': True,
            'message': f'{product_name} removed from cart',
            'cart_total': float(cart_total),
            'cart_count': cart_count,
            'item_removed': True
        })
        
        return response if not is_ajax else HttpResponse(status=204)
        
    except Exception as e:
        import logging
        import traceback
        logger = logging.getLogger(__name__)
        logger.error(f"Error removing from cart: {str(e)}\n{traceback.format_exc()}")
        response = JsonResponse(
            {'success': False, 'message': 'An error occurred while removing the item from your cart'}, 
            status=500
        )
        return response if not is_ajax else HttpResponse(status=204)

@require_http_methods(["POST"])
def update_cart(request, item_id):
    """
    Update the quantity of an item in the cart. Works for both authenticated and guest users.
    """
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    
    try:
        # Get the appropriate cart based on authentication
        if request.user.is_authenticated:
            cart = Cart.objects.get(user=request.user)
        else:
            if not request.session.session_key:
                response = JsonResponse(
                    {'success': False, 'message': 'No active session'}, 
                    status=400
                )
                return response if not is_ajax else HttpResponse(status=204)
                
            try:
                cart = Cart.objects.get(
                    session_key=request.session.session_key,
                    user=None  # Only get guest carts
                )
            except Cart.DoesNotExist:
                response = JsonResponse(
                    {'success': False, 'message': 'Cart not found'}, 
                    status=404
                )
                return response if not is_ajax else HttpResponse(status=204)
        
        # Get the cart item
        cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
        
        # Get and validate quantity
        try:
            quantity = int(request.POST.get('quantity', 1))
            if quantity < 0:
                raise ValueError("Quantity cannot be negative")
        except (ValueError, TypeError):
            response = JsonResponse(
                {'success': False, 'message': 'Invalid quantity'}, 
                status=400
            )
            return response if not is_ajax else HttpResponse(status=204)
        
        # Handle quantity 0 (remove item)
        if quantity == 0:
            product_name = cart_item.product.name
            cart_item.delete()
            
            # Get updated cart counts
            cart_items = cart.items.select_related('product').all()
            cart_count = sum(item.quantity for item in cart_items)
            cart_total = sum(item.product.price * item.quantity for item in cart_items)
            
            response = JsonResponse({
                'success': True,
                'message': f'{product_name} removed from cart',
                'cart_count': cart_count,
                'cart_total': float(cart_total),
                'item_removed': True
            })
            return response if not is_ajax else HttpResponse(status=204)
        
        # Check stock
        if quantity > cart_item.product.stock:
            response = JsonResponse({
                'success': False, 
                'message': f'Only {cart_item.product.stock} available in stock',
                'max_quantity': cart_item.product.stock,
                'quantity': cart_item.quantity
            }, status=400)
            return response if not is_ajax else HttpResponse(status=204)
        
        # Update quantity
        cart_item.quantity = quantity
        cart_item.save()
        
        # Update cart timestamps
        cart.save(update_fields=['updated_at'])
        
        # Get updated cart counts and totals
        cart_items = cart.items.select_related('product').all()
        cart_count = sum(item.quantity for item in cart_items)
        cart_total = sum(item.product.price * item.quantity for item in cart_items)
        
        response = JsonResponse({
            'success': True,
            'message': 'Cart updated successfully',
            'cart_count': cart_count,
            'quantity': cart_item.quantity,
            'item_total': float(cart_item.product.price * cart_item.quantity),
            'cart_total': float(cart_total)
        })
        
        return response if not is_ajax else HttpResponse(status=204)
        
    except Exception as e:
        import logging
        import traceback
        logger = logging.getLogger(__name__)
        logger.error(f"Error updating cart: {str(e)}\n{traceback.format_exc()}")
        response = JsonResponse(
            {'success': False, 'message': 'An error occurred while updating your cart'}, 
            status=500
        )
        return response if not is_ajax else HttpResponse(status=204)

def view_cart(request):
    """
    View the shopping cart. Works for both authenticated and guest users.
    """
    try:
        # Get the appropriate cart based on authentication
        if request.user.is_authenticated:
            # For authenticated users, get their cart or create a new one
            cart, created = Cart.objects.get_or_create(user=request.user)
        else:
            # For guest users, try to get cart from session
            if not request.session.session_key:
                request.session.create()
            
            # Try to get existing guest cart
            cart = None
            if 'cart_id' in request.session:
                try:
                    cart = Cart.objects.get(
                        id=request.session['cart_id'],
                        user=None  # Only get guest carts
                    )
                except (Cart.DoesNotExist, ValueError):
                    # Invalid cart ID in session, remove it
                    del request.session['cart_id']
            
            # If no cart exists, create a new one
            if not cart:
                cart = Cart.objects.create(session_key=request.session.session_key)
                request.session['cart_id'] = str(cart.id)
        
        # Get cart items with product details
        cart_items = cart.items.select_related('product').all()
        
        # Handle empty cart
        if not cart_items:
            return render(request, 'shop/cart.html', {
                'cart': cart,
                'title': 'Your Shopping Cart',
                'cart_empty': True,
                'is_authenticated': request.user.is_authenticated
            })
        
        # Calculate cart totals
        cart_total = sum(item.product.price * item.quantity for item in cart_items)
        shipping_cost = 0 if cart_total >= 50 else 5.99
        
        context = {
            'cart': cart,
            'cart_items': cart_items,
            'title': 'Your Shopping Cart',
            'cart_total': cart_total,
            'shipping_cost': shipping_cost,
            'grand_total': cart_total + shipping_cost,
            'free_shipping_threshold': 50,
            'cart_empty': False,
            'is_authenticated': request.user.is_authenticated
        }
        
        return render(request, 'shop/cart.html', context)
    
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error viewing cart: {str(e)}")
        messages.error(request, 'An error occurred while loading your cart.')
        return redirect('shop:home')

@require_http_methods(["GET", "POST"])
def checkout(request):
    """
    Checkout process. Requires user to be authenticated.
    """
    # Redirect to login if not authenticated
    if not request.user.is_authenticated:
        request.session['next'] = 'shop:checkout'
        messages.info(request, 'Please sign in to complete your purchase')
        return redirect('users:login')
    
    try:
        # Get the user's cart
        cart = Cart.objects.filter(user=request.user).first()
        
        # If no cart exists, try to get guest cart from session
        if not cart and 'cart_id' in request.session:
            try:
                guest_cart = Cart.objects.get(
                    id=request.session['cart_id'],
                    user=None  # Only get guest carts
                )
                # Transfer guest cart to user
                guest_cart.user = request.user
                guest_cart.save()
                cart = guest_cart
                # Remove cart_id from session
                del request.session['cart_id']
            except (Cart.DoesNotExist, ValueError):
                pass
        
        # If still no cart, create a new one
        if not cart:
            cart = Cart.objects.create(user=request.user)
        
        # Get cart items with product details
        cart_items = cart.items.select_related('product').all()
        
        # Check if cart is empty
        if not cart_items:
            messages.warning(request, 'Your cart is empty.')
            return redirect('shop:cart')
        
        # Check stock before proceeding to checkout
        for item in cart_items:
            if item.quantity > item.product.stock:
                messages.error(
                    request,
                    f'Sorry, we only have {item.product.stock} of {item.product.name} in stock.'
                )
                return redirect('shop:cart')
        
        # Handle form submission
        if request.method == 'POST':
            try:
                # Create order with debug logging
                print(f"\n=== CHECKOUT DEBUG ===")
                print(f"User ID: {request.user.id}")
                print(f"Cart Items: {cart_items.count()}")
                print(f"Total Price: {sum(item.product.price * item.quantity for item in cart_items)}")
                print(f"Payment Method: {request.POST.get('payment_method', 'CARD')}")
                print(f"Shipping Address: {request.POST.get('shipping_address', '')}")
                print("===================\n")
                
                import logging
                logger = logging.getLogger(__name__)
                logger.info("Starting order creation...")
                
                # Log cart items before order creation
                logger.info(f"Cart items before order creation: {[(item.product.name, item.quantity) for item in cart_items]}")
                
                # Create order instance
                order = Order(
                    user=request.user,
                    total_price=sum(item.product.price * item.quantity for item in cart_items),
                    status='PENDING',
                    payment_method=request.POST.get('payment_method', 'CARD'),
                    shipping_address=request.POST.get('shipping_address', ''),
                    created_at=timezone.now()
                )
                # Save order to trigger stock adjustment
                order.save()
                
                logger.info(f"Order created with ID: {order.id}")
                logger.info(f"Order status: {order.status}")
                logger.info(f"Order total price: {order.total_price}")
                print(f"Order created: {order.id}")
                
                # Add items to order
                for item in cart_items:
                    OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        quantity=item.quantity,
                        price=item.product.price
                    )
                
                # Clear the cart
                cart.items.all().delete()
                
                # Clear cart from session if it exists
                if 'cart_id' in request.session:
                    del request.session['cart_id']
                
                # Prepare success message with order details
                success_message = (
                    f'Your order #{order.id} has been placed successfully!\n\n'
                    f'Order Total: ${float(order.total_price):.2f}\n'
                    f'Payment Method: {dict(Order.PAYMENT_METHODS).get(order.payment_method, order.payment_method)}\n\n'
                    'Thank you for your purchase! Your order is being processed.'
                )
                
                # Store the success message in the session so it persists after redirect
                messages.success(request, success_message)
                
                # Redirect to order detail page with success message
                return redirect('shop:order-detail', order_id=order.id)
                
            except Exception as e:
                import logging
                import traceback
                logger = logging.getLogger(__name__)
                error_details = f"Error during checkout: {str(e)}\n{traceback.format_exc()}"
                logger.error(error_details)
                messages.error(
                    request,
                    'An error occurred while processing your order. Please try again or contact support.'
                )
                return redirect('shop:checkout')
            
        # Calculate shipping and totals for the template
        cart_total = sum(item.product.price * item.quantity for item in cart_items)
        shipping_cost = 0 if cart_total >= 50 else 5.99
        
        # Get user's default shipping address if available
        default_address = ''
        if hasattr(request.user, 'profile') and request.user.profile.shipping_address:
            default_address = request.user.profile.shipping_address
        
        context = {
            'cart': cart,
            'cart_items': cart_items,
            'title': 'Checkout',
            'cart_total': cart_total,
            'shipping_cost': shipping_cost,
            'grand_total': cart_total + shipping_cost,
            'free_shipping_threshold': 50,
            'default_address': default_address,
            'PAYMENT_METHODS': Order.PAYMENT_METHODS
        }
        
        return render(request, 'shop/checkout.html', context)
    
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error in checkout: {str(e)}")
        messages.error(
            request,
            'An error occurred while loading the checkout page. Please try again.'
        )
        return redirect('shop:cart')
        return redirect('shop:cart')

@login_required
def order_list(request):
    """
    View to display all orders for the currently logged-in user.
    """
    try:
        # Debug information about the user
        print(f"\n=== ORDER LIST DEBUG ===")
        print(f"User ID: {request.user.id}")
        print(f"User Username: {request.user.username}")
        print(f"Is Authenticated: {request.user.is_authenticated}")
        print(f"Session Keys: {list(request.session.keys())}")
        
        # Attempt to get orders with detailed logging
        try:
            orders = Order.objects.filter(user=request.user)
            print(f"Raw orders query result: {list(orders.values('id', 'status', 'created_at'))}")
            
            # Add relationships
            orders = orders.select_related('user').prefetch_related('items__product').order_by('-created_at')
            print(f"Final orders count: {orders.count()}")
            
            return render(request, 'shop/order_list.html', {
                'orders': orders,
                'debug': {
                    'user': request.user.username,
                    'order_count': orders.count(),
                    'session_keys': list(request.session.keys())
                }
            })
            
        except Exception as db_error:
            print(f"Database error details: {str(db_error)}")
            logger = logging.getLogger(__name__)
            logger.error(f"Database error in order_list view: {str(db_error)}")
            messages.error(request, f"Database error: {str(db_error)}")
            return redirect('shop:home')
        
    except Exception as general_error:
        # Log the error with traceback
        import traceback
        error_details = f"Error in order_list view: {str(general_error)}\n{traceback.format_exc()}"
        print(error_details)
        logger = logging.getLogger(__name__)
        logger.error(error_details)
        messages.error(request, "An unexpected error occurred while retrieving your orders. Please try again.")
        
        # Show error message to user
        messages.error(request, 'An error occurred while retrieving your orders. Please try again.')
        return render(request, 'shop/order_list.html', {'orders': []})

def view_cart(request):
    """
    View the shopping cart. Works for both authenticated and guest users.
    """
    try:
        # Get or create cart based on authentication
        if request.user.is_authenticated:
            cart, created = Cart.objects.get_or_create(user=request.user)
        else:
            # For guest users, try to get cart from session
            cart = None
            if 'cart_id' in request.session:
                try:
                    cart = Cart.objects.get(
                        id=request.session['cart_id'],
                        user=None  # Only get guest carts
                    )
                except Cart.DoesNotExist:
                    # Invalid cart ID in session, remove it
                    del request.session['cart_id']
            
            # Create new cart if none exists
            if not cart:
                if not request.session.session_key:
                    request.session.create()
                cart = Cart.objects.create(session_key=request.session.session_key)
                request.session['cart_id'] = str(cart.id)
        
        # Get cart items with product details
        cart_items = cart.items.select_related('product').all()
        
        # Calculate cart totals
        cart_total = sum(item.product.price * item.quantity for item in cart_items)
        shipping_cost = 0 if cart_total >= 50 else 5.99  # Example shipping calculation
        
        context = {
            'cart': cart,
            'cart_items': cart_items,
            'cart_total': cart_total,
            'shipping_cost': shipping_cost,
            'grand_total': cart_total + shipping_cost,
            'is_authenticated': request.user.is_authenticated,
            'free_shipping_threshold': 50  # Example threshold for free shipping
        }
        
        return render(request, 'shop/cart.html', context)
    
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error viewing cart: {str(e)}")
        messages.error(request, 'An error occurred while loading your cart.')
        return redirect('shop:home')

@login_required
@require_GET
def search_products(request):
    """
    AJAX view to handle product search with autocomplete functionality.
    Returns JSON response with matching products.
    """
    from django.db.models import F
    
    query = request.GET.get('q', '').strip()
    
    if len(query) < 2:
        return JsonResponse([], safe=False)
    
    try:
        # Search in product name and description, only active products with stock > 0
        products = Product.objects.filter(
            Q(name__icontains=query) | 
            Q(description__icontains=query) |
            Q(category__name__icontains=query),
            is_active=True,
            stock__gt=0
        ).select_related('category').order_by('-date_added')[:10]  # Limit to 10 most recent results
        
        results = []
        for product in products:
            # Get the primary image URL or use a placeholder
            image_url = '/static/images/placeholder.png'
            try:
                primary_image = product.images.filter(is_primary=True).first()
                if primary_image and hasattr(primary_image, 'image') and primary_image.image:
                    image_url = primary_image.image.url
            except Exception as e:
                print(f"Error getting image for product {product.id}: {str(e)}")
            
            # Format the price
            try:
                price = "{:.2f}".format(float(product.price))
            except (TypeError, ValueError):
                price = "0.00"
            
            results.append({
                'id': product.id,
                'name': product.name,
                'slug': product.slug,
                'price': price,
                'image': image_url,
                'url': f'/product/{product.slug}/'  # Assuming this is your product URL pattern
            })
        
        return JsonResponse(results, safe=False)
    
    except Exception as e:
        print(f"Error in search_products: {str(e)}")
        return JsonResponse([], safe=False)


@login_required
def order_detail(request, order_id):
    """
    View to display details of a specific order.
    Only the user who placed the order can view its details.
    """
    try:
        order = get_object_or_404(Order, id=order_id)
        
        # Ensure the user is authenticated and owns the order
        if order.user != request.user:
            messages.warning(request, "You don't have permission to view this order.")
            return redirect('shop:order-list')
            
        # Get order items and calculate subtotal
        order_items = order.items.all()
        subtotal = sum(float(item.price) * item.quantity for item in order_items)
        
        # Calculate shipping cost (assuming flat rate for now)
        shipping_cost = 10.00  # Default shipping cost
        total = subtotal + shipping_cost
        
        # Prepare context
        context = {
            'order': order,
            'order_items': order_items,
            'subtotal': subtotal,
            'shipping_cost': shipping_cost,
            'total': total,
        }
        
        return render(request, 'shop/order_detail.html', context)
        
    except Order.DoesNotExist:
        messages.error(request, 'The requested order does not exist.')
        return redirect('shop:order-list')
        
    except Exception as e:
        # Log the error
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error in order_detail view: {str(e)}")
        
        # Show error message to user
        messages.error(request, 'An error occurred while retrieving the order details.')
        return redirect('shop:order-list')



class CategoryListView(ListView):
    model = Category
    template_name = 'shop/category_list.html'
    context_object_name = 'categories'
    
    def get_queryset(self):
        # Get all active categories with at least one product
        return Category.objects.filter(products__isnull=False).distinct().order_by('name')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Add debug info
        context['debug'] = {
            'categories_count': self.get_queryset().count(),
            'all_categories_count': Category.objects.count(),
        }
        return context


class CategoryProductView(ListView):
    model = Product
    template_name = 'shop/category_products.html'
    context_object_name = 'products'
    paginate_by = 12

    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['slug'])
        
        # Get all active products in the category
        queryset = Product.objects.filter(
            category=self.category, 
            is_active=True
        )
        
        # Prefetch related data to avoid N+1 queries
        queryset = queryset.prefetch_related(
            'category',
            Prefetch(
                'image_mappings',
                queryset=ProductImageMapping.objects.select_related('image').order_by('-is_primary', 'order'),
                to_attr='prefetched_image_mappings'
            )
        )
        
        # Get sort parameter from request
        sort_by = self.request.GET.get('sort', 'newest')
        
        # Apply sorting
        if sort_by == 'price_asc':
            queryset = queryset.order_by('price')
        elif sort_by == 'price_desc':
            queryset = queryset.order_by('-price')
        elif sort_by == 'name_asc':
            queryset = queryset.order_by('name')
        elif sort_by == 'name_desc':
            queryset = queryset.order_by('-name')
        else:  # Default: newest first
            queryset = queryset.order_by('-created_at')
            
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        context['sort_by'] = self.request.GET.get('sort', 'newest')
        
        # Add primary images to each product
        for product in context['products']:
            # Initialize primary_image as None
            product.primary_image = None
            
            # First try to get from prefetched image mappings
            if hasattr(product, 'prefetched_image_mappings') and product.prefetched_image_mappings:
                # The first one should be the primary (ordered by -is_primary)
                primary_mapping = product.prefetched_image_mappings[0]
                if primary_mapping and hasattr(primary_mapping, 'image') and primary_mapping.image:
                    product.primary_image = primary_mapping.image
            
            # If no image found in mappings, try the legacy image field
            if not product.primary_image and product.image:
                # Create a dummy ProductImage for the legacy image
                from shop.models import ProductImage
                product.primary_image = type('DummyImage', (), {
                    'image': product.image,
                    'alt_text': product.name,
                    'url': product.image.url,
                    'is_legacy': True
                })
        
        return context

# Tech Landing Page Views
def tech_landing(request):
    """View for the main tech landing page with products and reviews"""
    # Get latest products as featured (only with categories)
    featured_products = Product.objects.filter(
        category__isnull=False,  # Only products with a category
        is_active=True
    ).order_by('-created_at')[:8]
    
    # Get more recent products (only with categories)
    latest_products = Product.objects.filter(
        category__isnull=False,  # Only products with a category
        is_active=True
    ).order_by('-created_at')[8:16]
    
    # Get all categories with product counts and slugs
    from django.db.models import Count
    from shop.models import Category
    
    # Check if we have any categories with products
    categories = Category.objects.annotate(
        product_count=Count('products')
    ).filter(product_count__gt=0).order_by('-product_count')[:6]
    
    # If no categories with products exist, create some default tech categories
    if not categories.exists():
        default_categories = [
            {
                'name': 'Gaming Laptops',
                'slug': 'gaming-laptops',
                'description': 'High-performance laptops for gaming and content creation.',
            },
            {
                'name': 'Mechanical Keyboards',
                'slug': 'mechanical-keyboards',
                'description': 'Premium mechanical keyboards for typing and gaming enthusiasts.',
            },
            {
                'name': 'Gaming Mice',
                'slug': 'gaming-mice',
                'description': 'High-precision gaming mice with customizable features.',
            },
            {
                'name': 'Monitors',
                'slug': 'monitors',
                'description': 'High-refresh rate and 4K monitors for work and play.',
            },
            {
                'name': 'Headphones',
                'slug': 'headphones',
                'description': 'Premium audio experience with noise cancellation.',
            },
            {
                'name': 'Smartphones',
                'slug': 'smartphones',
                'description': 'Latest smartphones with cutting-edge technology.',
            }
        ]
        
        for cat_data in default_categories:
            # Check if category already exists
            if not Category.objects.filter(slug=cat_data['slug']).exists():
                # Create the category without an image
                Category.objects.create(
                    name=cat_data['name'],
                    slug=cat_data['slug'],
                    description=cat_data['description']
                )
        
        # Now get the categories again
        categories = Category.objects.annotate(
            product_count=Count('products')
        ).order_by('-product_count')[:6]
    
    # Get reviews (you can implement this later with a Review model)
    # reviews = Review.objects.filter(approved=True).order_by('-created_at')[:3]
    
    # Get cart for the user
    cart = request.user.cart if request.user.is_authenticated else None
    
    context = {
        'featured_products': featured_products,
        'latest_products': latest_products,
        'categories': categories,
        'cart': cart,
        # 'reviews': reviews,
    }
    return render(request, 'shop/tech_landing.html', context)

def tech_solutions(request):
    """View for the tech solutions page"""
    return render(request, 'shop/tech_solutions.html')
