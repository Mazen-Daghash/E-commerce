import logging
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from django.utils import timezone
from .models import Product

logger = logging.getLogger(__name__)

@receiver(pre_save, sender=Product)
def log_stock_changes(sender, instance, **kwargs):
    """Log changes to product stock levels"""
    if instance.pk:  # Only for existing products
        try:
            old_instance = Product.objects.get(pk=instance.pk)
            if old_instance.stock != instance.stock:
                logger.info(
                    f"Stock change for product {instance.id} ({instance.name}): "
                    f"{old_instance.stock} -> {instance.stock} "
                    f"(change: {instance.stock - old_instance.stock}) at {timezone.now()}"
                )
                
                # Log the stack trace to see what's causing the change
                import traceback
                stack_trace = ''.join(traceback.format_stack())
                logger.debug(f"Stock change stack trace for product {instance.id}:\n{stack_trace}")
                
        except Product.DoesNotExist:
            pass

@receiver(post_save, sender=Product)
def log_new_products(sender, instance, created, **kwargs):
    """Log when new products are created"""
    if created:
        logger.info(
            f"New product created: {instance.id} ({instance.name}) "
            f"with stock {instance.stock} at {timezone.now()}"
        )
