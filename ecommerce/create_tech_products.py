# create_tech_products.py
from django.core.management.base import BaseCommand
from shop.models import Category, Product

class Command(BaseCommand):
    help = 'Creates tech categories and products'

    def handle(self, *args, **options):
        # 1. Smartphones
        smartphones = Category.objects.create(
            name='Smartphones',
            slug='smartphones',
            is_active=True,
            description='Latest smartphones from top brands'
        )
        
        Product.objects.create(
            name='iPhone 15 Pro',
            slug='iphone-15-pro',
            description='6.1-inch Super Retina XDR display, A17 Pro chip, 48MP camera',
            price=999.99,
            stock=30,
            category=smartphones,
            is_active=True
        )
        
        Product.objects.create(
            name='Samsung Galaxy S24 Ultra',
            slug='s24-ultra',
            description='6.8-inch Dynamic AMOLED 2X, Snapdragon 8 Gen 3, 200MP camera',
            price=1299.99,
            stock=25,
            category=smartphones,
            is_active=True
        )
        
        Product.objects.create(
            name='Google Pixel 8 Pro',
            slug='pixel-8-pro',
            description='6.7-inch QHD+ display, Google Tensor G3, 50MP main camera',
            price=999.00,
            stock=20,
            category=smartphones,
            is_active=True
        )

        # 2. Laptops
        laptops = Category.objects.create(
            name='Laptops',
            slug='laptops',
            is_active=True,
            description='High-performance laptops for work and play'
        )
        
        Product.objects.create(
            name='MacBook Pro 16" M3 Max',
            slug='macbook-pro-16-m3',
            description='16.2-inch Liquid Retina XDR, M3 Max chip, 32GB RAM, 1TB SSD',
            price=3499.00,
            stock=15,
            category=laptops,
            is_active=True
        )
        
        Product.objects.create(
            name='Dell XPS 15',
            slug='xps-15-2024',
            description='15.6" 4K OLED, Intel Core i9-13900H, RTX 4070, 32GB RAM, 1TB SSD',
            price=2499.99,
            stock=12,
            category=laptops,
            is_active=True
        )
        
        Product.objects.create(
            name='Lenovo ThinkPad X1 Carbon Gen 11',
            slug='thinkpad-x1-gen11',
            description='14" WUXGA, Intel Core i7-1365U, 32GB RAM, 1TB SSD',
            price=1899.00,
            stock=18,
            category=laptops,
            is_active=True
        )

        # 3. Smartwatches
        smartwatches = Category.objects.create(
            name='Smartwatches',
            slug='smartwatches',
            is_active=True,
            description='Stay connected with smart wearables'
        )
        
        Product.objects.create(
            name='Apple Watch Series 9',
            slug='apple-watch-9',
            description='45mm GPS + Cellular, Aluminum Case, Midnight Sport Band',
            price=429.00,
            stock=35,
            category=smartwatches,
            is_active=True
        )
        
        Product.objects.create(
            name='Samsung Galaxy Watch 6 Classic',
            slug='galaxy-watch-6',
            description='47mm, Bluetooth, Rotating Bezel, Black',
            price=429.99,
            stock=28,
            category=smartwatches,
            is_active=True
        )
        
        Product.objects.create(
            name='Garmin Venu 3',
            slug='garmin-venu-3',
            description='45mm, GPS, Health and Fitness Smartwatch',
            price=449.99,
            stock=22,
            category=smartwatches,
            is_active=True
        )

        # 4. Headphones
        headphones = Category.objects.create(
            name='Headphones',
            slug='headphones',
            is_active=True,
            description='Premium audio experience'
        )
        
        Product.objects.create(
            name='Sony WH-1000XM5',
            slug='sony-wh1000xm5',
            description='Wireless Noise Cancelling Overhead Headphones',
            price=399.99,
            stock=25,
            category=headphones,
            is_active=True
        )
        
        Product.objects.create(
            name='Bose QuietComfort Ultra',
            slug='bose-qc-ultra',
            description='Wireless Noise Cancelling Earbuds',
            price=299.00,
            stock=30,
            category=headphones,
            is_active=True
        )
        
        Product.objects.create(
            name='Apple AirPods Max',
            slug='airpods-max',
            description='Wireless Over-Ear Headphones, Silver',
            price=549.00,
            stock=18,
            category=headphones,
            is_active=True
        )

        # 5. Tablets
        tablets = Category.objects.create(
            name='Tablets',
            slug='tablets',
            is_active=True,
            description='Powerful tablets for work and entertainment'
        )
        
        Product.objects.create(
            name='iPad Pro 12.9" (6th Gen)',
            slug='ipad-pro-12-9-6th',
            description='M2 chip, 1TB, Wi-Fi + Cellular, 12.9-inch Liquid Retina XDR',
            price=1799.00,
            stock=15,
            category=tablets,
            is_active=True
        )
        
        Product.objects.create(
            name='Samsung Galaxy Tab S9 Ultra',
            slug='tab-s9-ultra',
            description='14.6" AMOLED, 12GB RAM, 1TB Storage, S Pen included',
            price=1399.99,
            stock=12,
            category=tablets,
            is_active=True
        )
        
        Product.objects.create(
            name='Microsoft Surface Pro 9',
            slug='surface-pro-9',
            description='13" Touchscreen, Intel Core i7, 16GB RAM, 1TB SSD',
            price=1899.00,
            stock=10,
            category=tablets,
            is_active=True
        )

        # 6. Gaming Consoles
        gaming = Category.objects.create(
            name='Gaming Consoles',
            slug='gaming-consoles',
            is_active=True,
            description='Next-gen gaming experiences'
        )
        
        Product.objects.create(
            name='PlayStation 5 Digital Edition',
            slug='ps5-digital',
            description='4K Gaming, 1TB SSD, White',
            price=449.99,
            stock=20,
            category=gaming,
            is_active=True
        )
        
        Product.objects.create(
            name='Xbox Series X',
            slug='xbox-series-x',
            description='1TB SSD, 4K Gaming, Black',
            price=499.99,
            stock=18,
            category=gaming,
            is_active=True
        )
        
        Product.objects.create(
            name='Nintendo Switch OLED Model',
            slug='switch-oled',
            description='White Joy-Con, 7-inch OLED screen, 64GB storage',
            price=349.99,
            stock=25,
            category=gaming,
            is_active=True
        )

        self.stdout.write(self.style.SUCCESS('Successfully created tech products and categories!'))