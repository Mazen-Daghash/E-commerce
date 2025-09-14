from django.core.management.base import BaseCommand
from django.core.files import File
from shop.models import Product, Category
import os
import random
import requests
from io import BytesIO
from django.core.files.images import ImageFile
from django.conf import settings
from django.core.files.storage import default_storage
from pathlib import Path
from urllib.parse import urlparse
import time

def get_or_create_category(name, parent=None):
    category, created = Category.objects.get_or_create(
        name=name,
        parent=parent,
        defaults={'slug': name.lower().replace(' ', '-')}
    )
    if created:
        print(f"Created category: {name}")
    return category

class Command(BaseCommand):
    help = 'Populates the database with sample products and categories'
    
    def handle(self, *args, **options):
        # Create categories
        electronics = get_or_create_category('Electronics')
        computers = get_or_create_category('Computers', electronics)
        phones = get_or_create_category('Phones & Accessories', electronics)
        audio = get_or_create_category('Audio', electronics)
        
        fashion = get_or_create_category('Fashion')
        men = get_or_create_category("Men's Fashion", fashion)
        women = get_or_create_category("Women's Fashion", fashion)
        
        home = get_or_create_category('Home & Kitchen')
        
        # Sample product data with categories and placeholder images
        products = [
            {
                'name': 'Wireless Headphones Pro',
                'description': 'Premium noise-canceling wireless headphones with 40mm drivers and 30-hour battery life.',
                'price': 249.99,
                'stock': 35,
                'category': audio,
                'image_url': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8aGVhZHBob25lc3xlbnwwfHwwfHx8MA%3D%3D'
            },
            {
                'name': 'Smartphone X Pro',
                'description': '6.7" AMOLED display, 108MP camera, 8K video, 5000mAh battery with fast charging.',
                'price': 999.99,
                'stock': 25,
                'category': phones,
                'image_url': 'https://images.unsplash.com/photo-1611791484673-13bff8e9aec1?w=500&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8c21hcnRwaG9uZXxlbnwwfHwwfHx8MA%3D%3D'
            },
            {
                'name': 'Gaming Laptop Pro',
                'description': '15.6" 4K display, Intel i9, 32GB RAM, 1TB SSD, RTX 3080, Windows 11 Pro.',
                'price': 2499.99,
                'stock': 15,
                'category': computers,
                'image_url': 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=500&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8bGFwdG9wfGVufDB8fDB8fHww'
            },
            {
                'name': 'Smart Watch 4',
                'description': 'Health & fitness tracker, blood oxygen monitor, sleep tracking, 7-day battery life.',
                'price': 199.99,
                'stock': 40,
                'category': electronics,
                'image_url': 'https://images.unsplash.com/photo-1546868871-7041f2a55e12?w=500&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8c21hcnR3YXRjaHxlbnwwfHwwfHx8MA%3D%3D'
            },
            {
                'name': 'Wireless Earbuds Pro',
                'description': 'Active noise cancellation, spatial audio, sweat & water resistant, 8hr battery.',
                'price': 179.99,
                'stock': 50,
                'category': audio,
                'image_url': 'https://images.unsplash.com/photo-1578319439584-104c94d37305?w=500&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8NHx8ZWFyYnVkc3xlbnwwfHwwfHx8MA%3D%3D'
            },
            {
                'name': '4K Smart TV 65"',
                'description': '65" 4K UHD Smart LED TV with HDR and built-in streaming apps.',
                'price': 699.99,
                'stock': 12,
                'category': electronics,
                'image_url': 'https://images.unsplash.com/photo-1593784991095-a205069470b6?w=500&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8dHZ8ZW58MHx8MHx8fDA%3D'
            },
            {
                'name': 'Men\'s Casual Shirt',
                'description': 'Comfortable cotton shirt for casual wear, available in multiple colors.',
                'price': 29.99,
                'stock': 100,
                'category': men,
                'image_url': 'https://images.unsplash.com/photo-1529374255404-311a2a4f1fd9?w=500&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8bWVuJTIwc2hpcnR8ZW58MHx8MHx8fDA%3D'
            },
            {
                'name': 'Women\'s Summer Dress',
                'description': 'Lightweight and breathable summer dress, perfect for warm weather.',
                'price': 39.99,
                'stock': 75,
                'category': women,
                'image_url': 'https://images.unsplash.com/photo-1576566588028-4147f3842f27?w=500&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MXx8d29tZW4lMjBkcmVzc3xlbnwwfHwwfHx8MA%3D%3D'
            },
            {
                'name': 'Coffee Maker',
                'description': '12-cup programmable coffee maker with thermal carafe and timer.',
                'price': 59.99,
                'stock': 30,
                'category': home,
                'image_url': 'https://images.unsplash.com/photo-1556911463-70803ddbde63?w=500&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8Y29mZmVlJTIwbWFrZXJ8ZW58MHx8MHx8fDA%3D'
            },
            {
                'name': 'Wireless Keyboard & Mouse Combo',
                'description': 'Ergonomic wireless keyboard and mouse set with 2.4GHz USB receiver.',
                'price': 49.99,
                'stock': 45,
                'category': computers,
                'image_url': 'https://images.unsplash.com/photo-1587825140708-dfaf72aea4f5?w=500&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8a2V5Ym9hcmQlMjBhbmQlMjBtb3VzZXxlbnwwfHwwfHx8MA%3D%3D'
            },
        ]
        
        # Create media directory if it doesn't exist
        products_dir = os.path.join(settings.MEDIA_ROOT, 'products')
        os.makedirs(products_dir, exist_ok=True)
        
        # Create sample products
        for product_data in products:
            # Check if product already exists
            if not Product.objects.filter(name=product_data['name']).exists():
                try:
                    # Download and save the product image
                    image_url = product_data.pop('image_url')
                    try:
                        # Add a small delay to avoid rate limiting
                        time.sleep(1)
                        
                        # Parse the URL to get the file extension
                        parsed_url = urlparse(image_url)
                        file_ext = os.path.splitext(parsed_url.path)[1] or '.jpg'
                        
                        # Generate a unique filename
                        filename = f"{product_data['name'].lower().replace(' ', '_')}_{int(time.time())}{file_ext}"
                        filepath = os.path.join('products', filename)
                        full_path = os.path.join(settings.MEDIA_ROOT, filepath)
                        
                        # Create products directory if it doesn't exist
                        os.makedirs(os.path.dirname(full_path), exist_ok=True)
                        
                        # Download the image
                        response = requests.get(image_url, stream=True, timeout=10)
                        response.raise_for_status()
                        
                        # Save the image
                        with open(full_path, 'wb') as f:
                            for chunk in response.iter_content(chunk_size=8192):
                                f.write(chunk)
                        
                        # Create the product with the image
                        product = Product(
                            **product_data,
                            image=filepath,
                            slug=slugify(product_data['name'])
                        )
                        product.save()
                        self.stdout.write(self.style.SUCCESS(f'Created product: {product.name}'))
                        
                    except Exception as e:
                        # If image download fails, create the product without an image
                        self.stdout.write(self.style.WARNING(f"Could not download image for {product_data['name']}: {str(e)}. Creating without image."))
                        product = Product(
                            **product_data,
                            slug=slugify(product_data['name'])
                        )
                        product.save()
                        self.stdout.write(self.style.SUCCESS(f'Created product (no image): {product.name}'))
                        
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f"Error creating product {product_data['name']}: {str(e)}"))
            else:
                self.stdout.write(self.style.WARNING(f'Product already exists: {product_data["name"]}'))
        
        self.stdout.write(self.style.SUCCESS('Successfully populated products and categories'))
