from django.apps import AppConfig

class ShopConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'shop'
    
    def ready(self):
        import shop.signals  # Import signals when the app is ready
        import shop.stock_logger  # Import stock logger to track stock changes
        import shop.product_signals  # Import product signals to track stock changes
