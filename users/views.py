from django.shortcuts import render, redirect
from django.contrib import messages, auth
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from django.views.generic.edit import FormView
from django.http import HttpResponseRedirect
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect
from shop.models import Cart, CartItem, Order
from .forms import UserRegisterForm, UserUpdateForm, UserLoginForm

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Your account has been created! You are now able to log in')
            return redirect('users:login')
    else:
        form = UserRegisterForm()
    return render(request, 'users/register.html', {'form': form})

@login_required
def profile(request):
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        if u_form.is_valid():
            u_form.save()
            messages.success(request, f'Your account has been updated!')
            return redirect('users:profile')
    else:
        u_form = UserUpdateForm(instance=request.user)

    context = {
        'u_form': u_form,
    }
    try:
        # Get user's orders
        orders = Order.objects.filter(user=request.user).order_by('-created_at')
        context['orders'] = orders
    except Exception as e:
        messages.error(request, f"An error occurred while retrieving your orders: {str(e)}")
        context['orders'] = []
    return render(request, 'users/profile.html', context)

class CustomLogoutView(LogoutView):
    """
    Custom logout view that properly clears the session and cart.
    Handles both GET and POST requests for better compatibility.
    """
    next_page = 'shop:home'
    http_method_names = ['get', 'post', 'options']  # Allow GET requests
    
    def dispatch(self, request, *args, **kwargs):
        # Clear the cart from session
        if 'cart_id' in request.session:
            try:
                # Get the cart and delete it
                cart = Cart.objects.get(id=request.session['cart_id'])
                cart.delete()
            except (Cart.DoesNotExist, ValueError):
                pass
            del request.session['cart_id']
        
        # Clear all session data
        request.session.flush()
        
        # Log the user out
        auth_logout(request)
        
        messages.success(request, 'You have been successfully logged out.')
        
        # If it's an AJAX request, return JSON response
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            from django.http import JsonResponse
            return JsonResponse({
                'success': True,
                'redirect': self.get_next_page()
            })
            
        return super().dispatch(request, *args, **kwargs)


class CustomLoginView(LoginView):
    """
    Custom login view that handles cart merging when a user logs in.
    If the user has a guest cart (in session), it will be merged with their account cart.
    """
    form_class = UserLoginForm
    template_name = 'users/login.html'
    redirect_authenticated_user = True
    
    def get_success_url(self):
        # Check for next parameter in URL or session
        next_url = self.request.GET.get('next') or self.request.session.get('next')
        if next_url:
            # Clear the session next URL to avoid carrying it over
            if 'next' in self.request.session:
                del self.request.session['next']
            return next_url
        return reverse_lazy('shop:home')
    
    def form_valid(self, form):
        """
        Handle the form submission when it's valid.
        Merges the guest cart with the user's cart if they have one.
        """
        # Get the user from the form
        user = form.get_user()
        
        # Ensure we have a session key
        if not self.request.session.session_key:
            self.request.session.create()
        
        session_key = self.request.session.session_key
        
        try:
            # Check if there's a guest cart
            guest_cart = Cart.objects.filter(
                session_key=session_key, 
                user__isnull=True
            ).first()
            
            if guest_cart and guest_cart.items.exists():
                # Get or create user's cart
                user_cart, created = Cart.objects.get_or_create(
                    user=user,
                    defaults={'created_at': timezone.now()}
                )
                
                # If user already has a cart, merge the carts
                if not created:
                    # Merge guest cart items into user's cart
                    for item in guest_cart.items.all():
                        cart_item, item_created = CartItem.objects.get_or_create(
                            cart=user_cart,
                            product=item.product,
                            defaults={'quantity': item.quantity}
                        )
                        if not item_created:
                            # If item already exists in user's cart, increase the quantity
                            cart_item.quantity += item.quantity
                            cart_item.save()
                    
                    # Delete the guest cart after merging
                    guest_cart.delete()
                else:
                    # If user doesn't have a cart, just update the guest cart's user
                    guest_cart.user = user
                    guest_cart.session_key = None
                    guest_cart.save()
                    
                # Update the session to use the new cart
                self.request.session['cart_id'] = user_cart.id
                
                # Show a message about the cart merge
                messages.info(
                    self.request,
                    'Your guest cart has been merged with your account cart.'
                )
                
        except Exception as e:
            # Log the error but don't prevent login
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error merging carts during login: {str(e)}")
        
        # Log the user in
        auth_login(self.request, user)
        
        # Redirect to the success URL
        return HttpResponseRedirect(self.get_success_url())
