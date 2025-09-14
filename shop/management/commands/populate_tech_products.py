from django.core.management.base import BaseCommand
from shop.models import Category, Product

class Command(BaseCommand):
    help = 'Populates the database with tech products and categories'

    def handle(self, *args, **options):
        # Clear existing data
        Product.objects.all().delete()
        Category.objects.all().delete()

        # Create categories
        categories = [
            {
                'name': 'Smartphones',
                'slug': 'smartphones',
                'description': 'Latest smartphones from top brands',
            },
            {
                'name': 'Laptops',
                'slug': 'laptops',
                'description': 'Powerful laptops for work and gaming',
            },
            {
                'name': 'Headphones',
                'slug': 'headphones',
                'description': 'High-quality audio devices',
            },
            {
                'name': 'Smart Watches',
                'slug': 'smart-watches',
                'description': 'Wearable technology for fitness and notifications',
            },
            {
                'name': 'Tablets',
                'slug': 'tablets',
                'description': 'Portable computing devices',
            },
            {
                'name': 'Gaming Consoles',
                'slug': 'gaming-consoles',
                'description': 'Latest gaming systems and accessories',
            },
        ]

        category_objects = {}
        for cat_data in categories:
            category = Category.objects.create(
                name=cat_data['name'],
                slug=cat_data['slug'],
                description=cat_data['description'],
                is_active=True
            )
            category_objects[cat_data['name']] = category

        # Create products for each category
        products = [
            # Smartphones
            {
                'name': 'iPhone 15 Pro',
                'slug': 'iphone-15-pro',
                'description': '6.1-inch Super Retina XDR display, A17 Pro chip, 48MP camera',
                'price': 999.00,
                'stock': 50,
                'sale_percentage': 0,
                'category': 'Smartphones',
            },
            {
                'name': 'Samsung Galaxy S24 Ultra',
                'slug': 'samsung-s24-ultra',
                'description': '6.8-inch Dynamic AMOLED, Snapdragon 8 Gen 3, 200MP camera',
                'price': 1299.99,
                'stock': 45,
                'sale_percentage': 0,
                'category': 'Smartphones',
            },
            {
                'name': 'Google Pixel 8 Pro',
                'slug': 'pixel-8-pro',
                'description': '6.7-inch OLED, Google Tensor G3, 50MP main camera',
                'price': 999.00,
                'stock': 60,
                'sale_percentage': 0,
                'category': 'Smartphones',
            },
            
            # Laptops
            {
                'name': 'MacBook Pro 16" M3 Max',
                'slug': 'macbook-pro-16-m3',
                'description': '16.2-inch Liquid Retina XDR, M3 Max chip, 32GB RAM, 1TB SSD',
                'price': 3499.00,
                'stock': 25,
                'sale_percentage': 0,
                'category': 'Laptops',
            },
            {
                'name': 'Dell XPS 15 (2024)',
                'slug': 'dell-xps-15-2024',
                'description': '15.6" 4K OLED, Intel Core i9-13900H, RTX 4070, 32GB RAM, 1TB SSD',
                'price': 2799.99,
                'stock': 30,
                'sale_percentage': 0,
                'category': 'Laptops',
            },
            {
                'name': 'ASUS ROG Zephyrus G14',
                'slug': 'asus-rog-zephyrus-g14',
                'description': '14" QHD 165Hz, Ryzen 9 7940HS, RTX 4060, 32GB RAM, 1TB SSD',
                'price': 1899.99,
                'stock': 35,
                'sale_percentage': 0,
                'category': 'Laptops',
            },
            
            # Headphones
            {
                'name': 'Sony WH-1000XM5',
                'slug': 'sony-wh-1000xm5',
                'description': 'Wireless Noise Cancelling Headphones with 30-hour battery life',
                'price': 399.99,
                'stock': 75,
                'sale_percentage': 0,
                'category': 'Headphones',
            },
            {
                'name': 'Bose QuietComfort Ultra',
                'slug': 'bose-quietcomfort-ultra',
                'description': 'Wireless Noise Cancelling Earbuds with Spatial Audio',
                'price': 299.00,
                'stock': 80,
                'sale_percentage': 0,
                'category': 'Headphones',
            },
            {
                'name': 'Apple AirPods Max',
                'slug': 'airpods-max',
                'description': 'Wireless Over-Ear Headphones with Active Noise Cancellation',
                'price': 549.00,
                'stock': 40,
                'sale_percentage': 0,
                'category': 'Headphones',
            },
            
            # Smart Watches
            {
                'name': 'Apple Watch Series 9',
                'slug': 'apple-watch-series-9',
                'description': '45mm GPS + Cellular, Starlight Aluminum Case',
                'price': 529.00,
                'stock': 55,
                'sale_percentage': 0,
                'category': 'Smart Watches',
            },
            {
                'name': 'Samsung Galaxy Watch 6 Classic',
                'slug': 'samsung-watch-6-classic',
                'description': '47mm, Bluetooth, Wear OS, Rotating Bezel',
                'price': 429.99,
                'stock': 45,
                'sale_percentage': 0,
                'category': 'Smart Watches',
            },
            {
                'name': 'Garmin Venu 3',
                'slug': 'garmin-venu-3',
                'description': '45mm GPS Smartwatch with Advanced Sleep Coaching',
                'price': 449.99,
                'stock': 35,
                'sale_percentage': 0,
                'category': 'Smart Watches',
            },
            
            # Tablets
            {
                'name': 'iPad Pro 12.9" (M2)',
                'slug': 'ipad-pro-12-9-m2',
                'description': '12.9-inch Liquid Retina XDR, 256GB, Wi-Fi',
                'price': 1099.00,
                'stock': 40,
                'sale_percentage': 0,
                'category': 'Tablets',
            },
            {
                'name': 'Samsung Galaxy Tab S9 Ultra',
                'slug': 'samsung-tab-s9-ultra',
                'description': '14.6" AMOLED, Snapdragon 8 Gen 2, 12GB RAM, 512GB',
                'price': 1199.99,
                'stock': 30,
                'sale_percentage': 0,
                'category': 'Tablets',
            },
            {
                'name': 'Microsoft Surface Pro 9',
                'slug': 'surface-pro-9',
                'description': '13" 120Hz, 12th Gen i7, 16GB RAM, 512GB SSD',
                'price': 1699.99,
                'stock': 25,
                'sale_percentage': 0,
                'category': 'Tablets',
            },
            
            # Gaming Consoles
            {
                'name': 'PlayStation 5',
                'slug': 'playstation-5',
                'description': 'PS5 Console with Ultra HD Blu-ray Disc Drive',
                'price': 499.99,
                'stock': 20,
                'sale_percentage': 0,
                'category': 'Gaming Consoles',
            },
            {
                'name': 'Xbox Series X',
                'slug': 'xbox-series-x',
                'description': '1TB SSD, 4K UHD Blu-ray, 4K HDR Gaming Console',
                'price': 499.99,
                'stock': 22,
                'sale_percentage': 0,
                'category': 'Gaming Consoles',
            },
            {
                'name': 'Nintendo Switch OLED Model',
                'slug': 'nintendo-switch-oled',
                'description': '7-inch OLED screen, 64GB internal storage',
                'price': 349.99,
                'stock': 35,
                'sale_percentage': 0,
                'category': 'Gaming Consoles',
            },
        ]

        # Delete existing products first
        Product.objects.all().delete()
        
        # Create products
        for prod_data in products:
            product = Product.objects.create(
                name=prod_data['name'],
                slug=prod_data['slug'],
                description=prod_data['description'],
                price=prod_data['price'],
                stock=prod_data['stock'],
                category=category_objects[prod_data['category']],
                sale_percentage=prod_data['sale_percentage'],
                is_active=True
            )
            print(f'Created product: {product.name}')

        self.stdout.write(self.style.SUCCESS('Successfully populated database with tech products!'))
