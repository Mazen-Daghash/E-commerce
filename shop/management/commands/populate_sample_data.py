from django.core.management.base import BaseCommand
from django.utils.text import slugify
from shop.models import Category, Product, ProductImage
import random

class Command(BaseCommand):
    help = 'Populates the database with sample categories and products'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')
        
        # Create sample categories if they don't exist
        categories_data = [
            {"name": "Laptops", "description": "High-performance laptops for work and play"},
            {"name": "Smartphones", "description": "Latest smartphones with cutting-edge features"},
            {"name": "Headphones", "description": "Premium audio experience"},
            {"name": "Smartwatches", "description": "Stay connected with smart wearables"},
            {"name": "Tablets", "description": "Powerful tablets for productivity and entertainment"},
            {"name": "Gaming", "description": "Gaming gear and accessories"},
        ]
        
        categories = []
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={
                    'description': cat_data['description'],
                    'slug': slugify(cat_data['name']),
                    'is_active': True
                }
            )
            categories.append(category)
            self.stdout.write(f"Created category: {category.name}")
        
        # Sample products data
        products_data = {
            "Laptops": [
                {"name": "Dell XPS 13", "price": 1299.99, "stock": 15, "description": "Ultra-thin bezel laptop with 13.4\" 4K display"},
                {"name": "MacBook Pro 14", "price": 1999.99, "stock": 10, "description": "Apple's professional laptop with M1 Pro chip"},
                {"name": "HP Spectre x360", "price": 1499.99, "stock": 12, "description": "Convertible laptop with OLED display"},
                {"name": "Lenovo ThinkPad X1 Carbon", "price": 1699.99, "stock": 8, "description": "Business laptop with military-grade durability"},
                {"name": "ASUS ROG Zephyrus G14", "price": 1599.99, "stock": 7, "description": "Powerful gaming laptop with Ryzen 9"},
                {"name": "Microsoft Surface Laptop 4", "price": 1299.99, "stock": 9, "description": "Sleek design with touchscreen"},
                {"name": "Acer Swift 3", "price": 799.99, "stock": 20, "description": "Affordable and lightweight ultrabook"},
            ],
            "Smartphones": [
                {"name": "iPhone 14 Pro", "price": 999.99, "stock": 25, "description": "Latest iPhone with A16 Bionic chip"},
                {"name": "Samsung Galaxy S23 Ultra", "price": 1199.99, "stock": 18, "description": "Samsung's flagship with S Pen"},
                {"name": "Google Pixel 7 Pro", "price": 899.99, "stock": 15, "description": "Best-in-class camera with Google AI"},
                {"name": "OnePlus 11", "price": 799.99, "stock": 12, "description": "Flagship killer with Snapdragon 8 Gen 2"},
                {"name": "Xiaomi 13 Pro", "price": 999.99, "stock": 10, "description": "Leica camera co-developed smartphone"},
                {"name": "Sony Xperia 1 IV", "price": 1599.99, "stock": 5, "description": "4K HDR OLED display for content creators"},
                {"name": "Nothing Phone (1)", "price": 599.99, "stock": 8, "description": "Unique design with Glyph Interface"},
            ],
            "Headphones": [
                {"name": "Sony WH-1000XM5", "price": 399.99, "stock": 15, "description": "Industry-leading noise cancellation"},
                {"name": "Bose QuietComfort 45", "price": 329.99, "stock": 12, "description": "Legendary comfort and noise cancellation"},
                {"name": "Apple AirPods Max", "price": 549.99, "stock": 8, "description": "Premium over-ear headphones with spatial audio"},
                {"name": "Sennheiser Momentum 4", "price": 349.99, "stock": 10, "description": "Superior sound quality with 60-hour battery"},
                {"name": "Bose QuietComfort Earbuds II", "price": 279.99, "stock": 14, "description": "True wireless earbuds with noise cancellation"},
                {"name": "Sony WF-1000XM4", "price": 279.99, "stock": 16, "description": "Premium wireless earbuds with LDAC"},
                {"name": "Jabra Elite 7 Pro", "price": 199.99, "stock": 20, "description": "Great sounding earbuds with ANC"},
            ],
            "Smartwatches": [
                {"name": "Apple Watch Series 8", "price": 399.99, "stock": 12, "description": "Advanced health monitoring"},
                {"name": "Samsung Galaxy Watch 5 Pro", "price": 449.99, "stock": 10, "description": "Premium Android smartwatch"},
                {"name": "Garmin Fenix 7", "price": 699.99, "stock": 6, "description": "Rugged GPS smartwatch for athletes"},
                {"name": "Fitbit Sense 2", "price": 299.99, "stock": 15, "description": "Health and wellness focused smartwatch"},
                {"name": "Garmin Venu 2 Plus", "price": 449.99, "stock": 8, "description": "Fitness smartwatch with voice assistant"},
                {"name": "Amazfit GTR 4", "price": 199.99, "stock": 12, "description": "Affordable smartwatch with long battery"},
                {"name": "Fossil Gen 6", "price": 299.99, "stock": 9, "description": "Fashionable Wear OS smartwatch"},
            ],
            "Tablets": [
                {"name": "iPad Pro 12.9"", "price": 1099.99, "stock": 8, "description": "Professional tablet with M2 chip"},
                {"name": "Samsung Galaxy Tab S8 Ultra", "price": 1099.99, "stock": 6, "description": "Large AMOLED display with S Pen"},
                {"name": "Microsoft Surface Pro 9", "price": 999.99, "stock": 5, "description": "Versatile 2-in-1 tablet/laptop"},
                {"name": "Lenovo Tab P12 Pro", "price": 799.99, "stock": 7, "description": "Android tablet with large display"},
                {"name": "Amazon Fire HD 10", "price": 149.99, "stock": 20, "description": "Affordable media consumption tablet"},
                {"name": "Xiaomi Pad 5", "price": 499.99, "stock": 10, "description": "Great value Android tablet"},
                {"name": "OnePlus Pad", "price": 479.99, "stock": 12, "description": "Smooth performance with 144Hz display"},
            ],
            "Gaming": [
                {"name": "PlayStation 5", "price": 499.99, "stock": 5, "description": "Next-gen gaming console"},
                {"name": "Xbox Series X", "price": 499.99, "stock": 5, "description": "4K gaming with Game Pass"},
                {"name": "Nintendo Switch OLED", "price": 349.99, "stock": 8, "description": "Hybrid gaming console"},
                {"name": "Steam Deck", "price": 399.99, "stock": 6, "description": "Portable PC gaming"},
                {"name": "Logitech G Pro X", "price": 129.99, "stock": 15, "description": "Pro gaming headset with Blue mic"},
                {"name": "Razer BlackWidow V4 Pro", "price": 249.99, "stock": 10, "description": "Mechanical gaming keyboard"},
                {"name": "Logitech G Pro X Superlight", "price": 159.99, "stock": 12, "description": "Ultra-lightweight gaming mouse"},
            ]
        }
        
        # Create products for each category
        for category in categories:
            if category.name in products_data:
                for product_data in products_data[category.name]:
                    # Generate a unique slug
                    base_slug = slugify(product_data['name'])
                    slug = base_slug
                    counter = 1
                    
                    while Product.objects.filter(slug=slug).exists():
                        slug = f"{base_slug}-{counter}"
                        counter += 1
                    
                    # Create the product
                    product = Product.objects.create(
                        name=product_data['name'],
                        slug=slug,
                        description=product_data['description'],
                        price=product_data['price'],
                        stock=product_data['stock'],
                        category=category,
                        is_active=True,
                        sku=f"{category.name[:3].upper()}{random.randint(1000, 9999)}",
                        barcode=f"{random.randint(100000000000, 999999999999)}"
                    )
                    
                    self.stdout.write(f"  - Created product: {product.name}")
        
        self.stdout.write(self.style.SUCCESS('Successfully populated the database with sample data!'))
