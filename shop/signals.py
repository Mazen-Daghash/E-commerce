from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver
from .models import Cart

@receiver(post_save, sender=User)
def create_user_cart(sender, instance, created, **kwargs):
    """
    Signal to create a cart when a new user is created.
    """
    if created:
        Cart.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_cart(sender, instance, **kwargs):
    """
    Signal to save the cart when the user is saved.
    """
    # Make sure the cart exists before trying to save it
    if hasattr(instance, 'cart'):
        instance.cart.save()
