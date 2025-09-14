import time
from django.core.management.base import BaseCommand
from django.db import connection
from django.db.models.signals import post_save
from shop.models import Product

# Track the last known stock values
last_known_stock = {}

def log_stock_change(sender, instance, created, **kwargs):
    """Log when a product's stock changes"""
    if not created and instance.pk in last_known_stock:
        old_stock = last_known_stock[instance.pk]
        if old_stock != instance.stock:
            print(f"\n=== STOCK CHANGE DETECTED ===")
            print(f"Product: {instance.name} (ID: {instance.pk})")
            print(f"Old stock: {old_stock}, New stock: {instance.stock}")
            print(f"Change: {instance.stock - old_known_stock[instance.pk]}")
            
            # Get the current stack trace to see what's changing the stock
            import traceback
            print("\nStack trace:")
            traceback.print_stack(limit=10)
            print("\n")
    
    # Update the last known stock value
    last_known_stock[instance.pk] = instance.stock

class Command(BaseCommand):
    help = 'Monitor stock changes in real-time'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting stock monitor. Press Ctrl+C to stop.'))
        
        # Connect the signal
        post_save.connect(log_stock_change, sender=Product)
        
        # Initial population of stock values
        for product in Product.objects.all():
            last_known_stock[product.pk] = product.stock
        
        self.stdout.write(f"Monitoring stock for {len(last_known_stock)} products...")
        
        try:
            while True:
                # Keep the script running
                time.sleep(1)
        except KeyboardInterrupt:
            self.stdout.write(self.style.SUCCESS('\nStopping stock monitor...'))
            # Disconnect the signal when stopping
            post_save.disconnect(log_stock_change, sender=Product)
            return
