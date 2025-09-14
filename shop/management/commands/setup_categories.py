from django.core.management.base import BaseCommand
from shop.models import Category, Product
from decimal import Decimal
import random
from django.utils.text import slugify

class Command(BaseCommand):
    help = 'Setup categories with exactly 6 products each'

    def handle(self, *args, **options):
        # Define new categories
        new_categories = [
            {
                'name': 'Smart Home',
                'description': 'Smart home devices and automation systems',
            },
            {
                'name': 'Monitors',
                'description': 'Computer monitors and displays for work and gaming',
            }
        ]

        # Define products with real brands and accurate pricing
        category_products = {
            'Smart Home': [
                {'name': 'Amazon Echo Dot (5th Gen) with clock', 'price': 59.99, 'stock': 45, 'brand': 'Amazon'},
                {'name': 'Google Nest Hub (2nd Gen)', 'price': 99.99, 'stock': 30, 'brand': 'Google'},
                {'name': 'Philips Hue White and Color Ambiance Starter Kit', 'price': 199.99, 'stock': 25, 'brand': 'Philips Hue'},
                {'name': 'Ring Video Doorbell Pro 2', 'price': 249.99, 'stock': 35, 'brand': 'Ring'},
                {'name': 'Nest Learning Thermostat', 'price': 249.99, 'stock': 20, 'brand': 'Google Nest'},
                {'name': 'August Wi-Fi Smart Lock', 'price': 229.99, 'stock': 18, 'brand': 'August'},
            ],
            'Monitors': [
                {'name': 'Dell 27" 4K U2720Q USB-C Monitor', 'price': 649.99, 'stock': 15, 'brand': 'Dell'},
                {'name': 'Samsung Odyssey G7 32" QHD 240Hz Gaming Monitor', 'price': 699.99, 'stock': 12, 'brand': 'Samsung'},
                {'name': 'LG 24" 24MP400-B 1080p IPS Monitor', 'price': 129.99, 'stock': 30, 'brand': 'LG'},
                {'name': 'Alienware 34" AW3423DW QD-OLED Gaming Monitor', 'price': 1299.99, 'stock': 8, 'brand': 'Alienware'},
                {'name': 'ASUS ProArt PA278QV 27" WQHD Monitor', 'price': 349.99, 'stock': 18, 'brand': 'ASUS'},
                {'name': 'Acer Predator XB273U GX 27" 240Hz Gaming Monitor', 'price': 899.99, 'stock': 10, 'brand': 'Acer'},
            ]
        }

        # Create or update categories and products
        for category_data in new_categories:
            category, created = Category.objects.get_or_create(
                name=category_data['name'],
                defaults={
                    'description': category_data['description'],
                    'slug': slugify(category_data['name']),
                    'is_active': True
                }
            )

            if created:
                self.stdout.write(self.style.SUCCESS(f'Created category: {category.name}'))
            else:
                self.stdout.write(f'Category already exists: {category.name}')

            # Add products to the category
            for product_data in category_products.get(category.name, []):
                product, created = Product.objects.get_or_create(
                    name=product_data['name'],
                    defaults={
                        'category': category,
                        'price': product_data['price'],
                        'stock': product_data['stock'],
                        'description': f'{product_data.get("brand", "")} {product_data["name"]}. High-quality product with premium features.',
                        'is_active': True,
                        'slug': slugify(f"{product_data.get('brand', '').lower()} {product_data['name'].lower()}"),
                        'compare_at_price': round(product_data['price'] * 1.2, 2)  # 20% higher than price
                    }
                )
                if created:
                    self.stdout.write(f'  - Created product: {product.name} (${product.price})')

        # Update existing categories to have exactly 6 products
        for category in Category.objects.all():
            products = list(category.products.all())
            current_count = len(products)
            
            if current_count > 6:
                # Remove excess products
                excess = products[6:]
                for product in excess:
                    product.delete()
                    self.stdout.write(f'Removed excess product: {product.name}')
            elif current_count < 6:
                # Add sample products if needed
                sample_products = [
                    {'name': f'Basic {category.name} {i+1}', 'price': 99.99, 'stock': 50}
                    for i in range(6 - current_count)
                ]
                
                for i, product_data in enumerate(sample_products, start=current_count + 1):
                    product = Product.objects.create(
                        name=f'Sample {category.name} {i}',
                        category=category,
                        price=product_data['price'],
                        stock=product_data['stock'],
                        description=f'Sample product {i} for {category.name}',
                        is_active=True,
                        slug=slugify(f'sample-{category.name}-{i}'),
                        compare_at_price=round(product_data['price'] * 1.2, 2)
                    )
                    self.stdout.write(f'  - Added sample product: {product.name}')

        self.stdout.write(self.style.SUCCESS('Category and product setup complete!'))
