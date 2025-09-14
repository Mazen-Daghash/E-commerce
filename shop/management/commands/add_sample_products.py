import os
import random
import requests
from io import BytesIO
from django.core.files import File
from django.core.management.base import BaseCommand
from shop.models import Category, Product, ProductImage, ProductImageMapping

class Command(BaseCommand):
    help = 'Add sample products to each category'

    def handle(self, *args, **options):
        # Get all active categories
        categories = Category.objects.all()
        
        # Product data for each category
        products_data = {
            'Laptops': [
                {
                    'name': 'MacBook Pro 14" M3 Pro',
                    'description': '14.2-inch Liquid Retina XDR display, M3 Pro chip, 16GB RAM, 512GB SSD, Space Gray',
                    'price': 1999.99,
                    'compare_at_price': 2199.99,
                    'stock': 15,
                    'image_url': 'https://images.unsplash.com/photo-1611186871348-b1ce696e5c09?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8bWFjYm9vayUyMHByb3xlbnwwfHwwfHx8MA%3D%3D'
                },
                {
                    'name': 'Dell XPS 15',
                    'description': '15.6-inch 4K UHD+ Touch, Intel i9-12900HK, 32GB RAM, 1TB SSD, NVIDIA RTX 3050 Ti',
                    'price': 2499.99,
                    'compare_at_price': 2699.99,
                    'stock': 12,
                    'image_url': 'https://images.unsplash.com/photo-1593642702821-8b61593e5d78?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8ZGVsbCUyMHhwcyUyMDE1fGVufDB8fDB8fHww'
                },
                {
                    'name': 'HP Spectre x360 14',
                    'description': '14-inch 3K2K OLED, Intel i7-1260P, 16GB RAM, 1TB SSD, Convertible 2-in-1',
                    'price': 1799.99,
                    'compare_at_price': 1999.99,
                    'stock': 8,
                    'image_url': 'https://images.unsplash.com/photo-1611186871348-b1ce696e5c09?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8aHAlMjBzcGVjdHJlJTIweDM2MHxlbnwwfHwwfHx8MA%3D%3D'
                },
                {
                    'name': 'Lenovo ThinkPad X1 Carbon',
                    'description': '14-inch WUXGA, Intel i7-1260P, 32GB RAM, 1TB SSD, Windows 11 Pro',
                    'price': 2199.99,
                    'compare_at_price': 2399.99,
                    'stock': 10,
                    'image_url': 'https://images.unsplash.com/photo-1611186871348-b1ce696e5c09?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8bGVub3ZvJTIwdGhpbmtwYWQlMjB4MSUyMGNhcmJvbnxlbnwwfHwwfHx8MA%3D%3D'
                },
                {
                    'name': 'ASUS ROG Zephyrus G14',
                    'description': '14-inch QHD 165Hz, AMD Ryzen 9 6900HS, 32GB RAM, 1TB SSD, RTX 3060',
                    'price': 1899.99,
                    'compare_at_price': 2099.99,
                    'stock': 6,
                    'image_url': 'https://images.unsplash.com/photo-1611186871348-b1ce696e5c09?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8YXN1cyUyMHJvZyUyMHplcGh5cnVzJTIwZzE0fGVufDB8fDB8fHww'
                }
            ],
            'Smartphones': [
                {
                    'name': 'iPhone 15 Pro Max',
                    'description': '6.7-inch Super Retina XDR, A17 Pro chip, 256GB, Titanium, 5G',
                    'price': 1199.99,
                    'compare_at_price': 1299.99,
                    'stock': 25,
                    'image_url': 'https://images.unsplash.com/photo-1697898706716-793d34f3e0b5?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8aXBob25lJTIwMTUlMjBwcm8lMjBtYXh8ZW58MHx8MHx8fDA%3D'
                },
                {
                    'name': 'Samsung Galaxy S24 Ultra',
                    'description': '6.8-inch Dynamic AMOLED 2X, Snapdragon 8 Gen 3, 12GB RAM, 512GB',
                    'price': 1299.99,
                    'compare_at_price': 1399.99,
                    'stock': 18,
                    'image_url': 'https://images.unsplash.com/photo-1702914062926-6b6d9d5f8b1d?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8c2Ftc3VuZyUyMGdhbGF4eSUyMHMyNCUyMHVsdHJhfGVufDB8fDB8fHww'
                },
                {
                    'name': 'Google Pixel 8 Pro',
                    'description': '6.7-inch LTPO OLED, Google Tensor G3, 12GB RAM, 256GB, 5G',
                    'price': 999.99,
                    'compare_at_price': 1099.99,
                    'stock': 15,
                    'image_url': 'https://images.unsplash.com/photo-1697898706716-793d34f3e0b5?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8Z29vZ2xlJTIwcGl4ZWwlMjA4JTIwcHJvfGVufDB8fDB8fHww'
                },
                {
                    'name': 'OnePlus 12',
                    'description': '6.82-inch LTPO AMOLED, Snapdragon 8 Gen 3, 16GB RAM, 512GB',
                    'price': 799.99,
                    'compare_at_price': 899.99,
                    'stock': 12,
                    'image_url': 'https://images.unsplash.com/photo-1697898706716-793d34f3e0b5?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8b25lcGx1cyUyMDEyfGVufDB8fDB8fHww'
                },
                {
                    'name': 'Xiaomi 14 Pro',
                    'description': '6.73-inch LTPO AMOLED, Snapdragon 8 Gen 3, 12GB RAM, 1TB',
                    'price': 1099.99,
                    'compare_at_price': 1199.99,
                    'stock': 10,
                    'image_url': 'https://images.unsplash.com/photo-1697898706716-793d34f3e0b5?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8eGlhb21pJTIwMTQlMjBwcm98ZW58MHx8MHx8fDA%3D'
                }
            ],
            'Tablets': [
                {
                    'name': 'iPad Pro 12.9-inch M2',
                    'description': '12.9-inch Liquid Retina XDR, M2 chip, 256GB, Wi-Fi + Cellular',
                    'price': 1299.99,
                    'compare_at_price': 1399.99,
                    'stock': 10,
                    'image_url': 'https://images.unsplash.com/photo-1611186871348-b1ce696e5c09?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8aXBhZCUyMHBybyUyMDEyLjklMjBpbmNofGVufDB8fDB8fHww'
                },
                {
                    'name': 'Samsung Galaxy Tab S9 Ultra',
                    'description': '14.6-inch Dynamic AMOLED 2X, Snapdragon 8 Gen 2, 12GB RAM, 512GB',
                    'price': 1199.99,
                    'compare_at_price': 1299.99,
                    'stock': 8,
                    'image_url': 'https://images.unsplash.com/photo-1697898706716-793d34f3e0b5?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8c2Ftc3VuZyUyMHRhYiUyMHM5JTIwdWx0cmF8ZW58MHx8MHx8fDA%3D'
                },
                {
                    'name': 'Microsoft Surface Pro 9',
                    'description': '13-inch PixelSense Flow, 12th Gen i7, 16GB RAM, 512GB SSD',
                    'price': 1499.99,
                    'compare_at_price': 1699.99,
                    'stock': 6,
                    'image_url': 'https://images.unsplash.com/photo-1675864645370-46d8efd42f9d?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8bWljcm9zb2Z0JTIwc3VyZmFjZSUyMHBybyUyMDl8ZW58MHx8MHx8fDA%3D'
                },
                {
                    'name': 'Lenovo Tab P12 Pro',
                    'description': '12.6-inch AMOLED, Snapdragon 870, 8GB RAM, 256GB, Stylus Support',
                    'price': 899.99,
                    'compare_at_price': 999.99,
                    'stock': 12,
                    'image_url': 'https://images.unsplash.com/photo-1611186871348-b1ce696e5c09?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8bGVub3ZvJTIwdGFiJTIwcDEyJTIwcHJvfGVufDB8fDB8fHww'
                },
                {
                    'name': 'Amazon Fire Max 11',
                    'description': '11-inch 2K, Octa-core, 4GB RAM, 128GB, with Keyboard & Stylus',
                    'price': 329.99,
                    'compare_at_price': 399.99,
                    'stock': 20,
                    'image_url': 'https://images.unsplash.com/photo-1697898706716-793d34f3e0b5?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8YW1hem9uJTIwZmlyZSUyMG1heCUyMDExfGVufDB8fDB8fHww'
                }
            ],
            'Wearables': [
                {
                    'name': 'Apple Watch Series 9',
                    'description': '45mm GPS + Cellular, Aluminum Case, Midnight Sport Band',
                    'price': 429.99,
                    'compare_at_price': 499.99,
                    'stock': 25,
                    'image_url': 'https://images.unsplash.com/photo-1697898706716-793d34f3e0b5?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8YXBwbGUlMjB3YXRjaCUyMHNlcmllcyUyMDl8ZW58MHx8MHx8fDA%3D'
                },
                {
                    'name': 'Samsung Galaxy Watch 6 Classic',
                    'description': '47mm, Bluetooth, Wear OS, Rotating Bezel, Black',
                    'price': 379.99,
                    'compare_at_price': 429.99,
                    'stock': 18,
                    'image_url': 'https://images.unsplash.com/photo-1697898706716-793d34f3e0b5?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8c2Ftc3VuZyUyMGdhbGF4eSUyMHdhdGNoJTIwNiUyMGNsYXNzaWN8ZW58MHx8MHx8fDA%3D'
                },
                {
                    'name': 'Fitbit Charge 6',
                    'description': 'Advanced Fitness Tracker with Built-in GPS, Heart Rate, and 7-day Battery',
                    'price': 159.95,
                    'compare_at_price': 179.95,
                    'stock': 30,
                    'image_url': 'https://images.unsplash.com/photo-1697898706716-793d34f3e0b5?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8Zml0Yml0JTIwY2hhcmdlJTIwNnx8ZW58MHx8MHx8fDA%3D'
                },
                {
                    'name': 'Garmin Venu 3',
                    'description': 'AMOLED Smartwatch with Advanced Sleep Coaching and Fitness Tracking',
                    'price': 449.99,
                    'compare_at_price': 499.99,
                    'stock': 15,
                    'image_url': 'https://images.unsplash.com/photo-1697898706716-793d34f3e0b5?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8Z2FybWluJTIwdmVudSUyMDN8ZW58MHx8MHx8fDA%3D'
                },
                {
                    'name': 'Xiaomi Smart Band 8 Pro',
                    'description': '1.74" AMOLED Display, 14-Day Battery, 150+ Sports Modes',
                    'price': 99.99,
                    'compare_at_price': 129.99,
                    'stock': 35,
                    'image_url': 'https://images.unsplash.com/photo-1697898706716-793d34f3e0b5?w=800&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8eGlhb21pJTIwc21hcnQlMjBiYW5kJTIwOHxlbnwwfHwwfHx8MA%3D%3D'
                }
            ]
        }

        for category in categories:
            self.stdout.write(self.style.SUCCESS(f'Processing category: {category.name}'))
            
            # Get products for this category or use a default set
            category_products = products_data.get(category.name, [])
            
            if not category_products:
                self.stdout.write(self.style.WARNING(f'No product data for category: {category.name}'))
                continue
                
            for product_data in category_products:
                try:
                    # Create the product
                    product = Product.objects.create(
                        category=category,
                        name=product_data['name'],
                        description=product_data['description'],
                        price=product_data['price'],
                        compare_at_price=product_data.get('compare_at_price'),
                        stock=product_data['stock'],
                        is_active=True
                    )
                    
                    self.stdout.write(self.style.SUCCESS(f'Created product: {product.name}'))
                    
                    # Download and save the product image
                    if 'image_url' in product_data:
                        try:
                            response = requests.get(product_data['image_url'])
                            if response.status_code == 200:
                                # Create a ProductImage instance
                                image_name = f"{product.slug}.jpg"
                                image_file = BytesIO(response.content)
                                
                                # Create the product image
                                product_image = ProductImage.objects.create(
                                    alt_text=product.name
                                )
                                product_image.image.save(image_name, File(image_file), save=True)
                                
                                # Create the mapping with this image as primary
                                ProductImageMapping.objects.create(
                                    product=product,
                                    image=product_image,
                                    is_primary=True
                                )
                                
                                self.stdout.write(self.style.SUCCESS(f'Added image to {product.name}'))
                            
                        except Exception as e:
                            self.stdout.write(self.style.ERROR(f'Error downloading image for {product.name}: {str(e)}'))
                    
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'Error creating product: {str(e)}'))
        
        self.stdout.write(self.style.SUCCESS('Successfully added sample products to all categories'))
