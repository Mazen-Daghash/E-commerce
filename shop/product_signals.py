import logging
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from django.utils import timezone
from django.db import transaction
from .models import Product

logger = logging.getLogger(__name__)

@receiver(pre_save, sender=Product)
def log_product_stock_changes(sender, instance, **kwargs):
    """Log changes to product stock levels"""
    if instance.pk:  # Only for existing products
        try:
            old_instance = Product.objects.get(pk=instance.pk)
            if old_instance.stock != instance.stock:
                # Get the current stack trace to see what's changing the stock
                import traceback
                stack_trace = '\n'.join(traceback.format_stack())
                
                # Log the stock change with stack trace
                logger.info(
                    f"STOCK CHANGE - Product: {instance.id} ({instance.name})\n"
                    f"Old stock: {old_instance.stock}, New stock: {instance.stock}, "
                    f"Change: {instance.stock - old_instance.stock}\n"
                    f"Time: {timezone.now()}\n"
                    f"Stack trace:\n{stack_trace}"
                )
                
        except Product.DoesNotExist:
            pass

@receiver(post_save, sender=Product)
def log_product_save(sender, instance, created, **kwargs):
    """Log when a product is saved"""
    if created:
        logger.info(
            f"NEW PRODUCT - ID: {instance.id}, Name: {instance.name}, "
            f"Initial Stock: {instance.stock}, Created: {timezone.now()}"
        )
    else:
        logger.debug(
            f"Product saved - ID: {instance.id}, Name: {instance.name}, "
            f"Current Stock: {instance.stock}, Updated: {timezone.now()}"
        )
