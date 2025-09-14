from django.core.management.base import BaseCommand
from django.db import transaction
from shop.models import Category, Product, ProductImage, ProductImageMapping

class Command(BaseCommand):
    help = 'Load initial tech products and categories'

    def handle(self, *args, **options):
        # Clear existing data
        with transaction.atomic():
            self.stdout.write("Deleting existing data...")
            ProductImageMapping.objects.all().delete()
            ProductImage.objects.all().delete()
            Product.objects.all().delete()
            Category.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Successfully deleted all existing data'))

            # Create tech categories and products
            self.create_tech_products()

    def create_tech_products(self):
        # Tech categories with sample products
        tech_categories = [
            {
                'name': 'Laptops',
                'slug': 'laptops',
                'description': 'Powerful laptops for work and gaming',
                'products': [
                    {
                        'name': 'MacBook Pro 14\" M3 Pro',
                        'slug': 'macbook-pro-14-m3-pro',
                        'description': '14.2-inch MacBook Pro with M3 Pro chip, 16GB RAM, 1TB SSD',
                        'price': 1999.99,
                        'compare_at_price': 2199.99,
                        'sku': 'MPB14M3P-001',
                        'image_url': 'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/mbp14-spacegray-select-202310?wid=904&hei=840&fmt=jpeg&qlt=90&.v=1697230830066'
                    },
                    {
                        'name': 'Dell XPS 15',
                        'slug': 'dell-xps-15',
                        'description': '15.6-inch 4K UHD+ Touch Laptop, Intel Core i9, 32GB RAM, 1TB SSD',
                        'price': 2499.99,
                        'compare_at_price': 2699.99,
                        'sku': 'DXP15-001',
                        'image_url': 'https://i.dell.com/is/image/DellContent/content/dam/ss2/product-images/dell-client-products/notebooks/xps-notebooks/xps-15-9520/media-gallery/notebook-xps-9520-t-black-gallery-1.psd?fmt=png-alpha&pscan=auto&scl=1&wid=4287&hei=1933&qlt=100,1&resMode=sharp2&size=4287,1933&chrss=full'
                    }
                ]
            },
            {
                'name': 'Smartphones',
                'slug': 'smartphones',
                'description': 'Latest smartphones and accessories',
                'products': [
                    {
                        'name': 'iPhone 15 Pro Max',
                        'slug': 'iphone-15-pro-max',
                        'description': '6.7-inch Super Retina XDR display, A17 Pro chip, 256GB',
                        'price': 1199.99,
                        'compare_at_price': 1299.99,
                        'sku': 'IP15PM-256',
                        'image_url': 'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/iphone-15-pro-finish-select-202309-6-1inch-bluetitanium?wid=2560&hei=1440&fmt=p-jpg&qlt=80&.v=1692846357183'
                    },
                    {
                        'name': 'Samsung Galaxy S24 Ultra',
                        'slug': 'samsung-galaxy-s24-ultra',
                        'description': '6.8-inch Dynamic AMOLED 2X, Snapdragon 8 Gen 3, 256GB',
                        'price': 1299.99,
                        'compare_at_price': 1399.99,
                        'sku': 'SGS24U-256',
                        'image_url': 'https://images.samsung.com/is/image/samsung/p6pim/levant/2401/gallery/levant-galaxy-s24-ultra-sm-s928b-sm-s928bztgmide-thumb-539888496?$320_320_PNG$'
                    }
                ]
            },
            {
                'name': 'Tablets',
                'slug': 'tablets',
                'description': 'Versatile tablets for work and entertainment',
                'products': [
                    {
                        'name': 'iPad Pro 12.9\" (6th Gen)',
                        'slug': 'ipad-pro-12-9-6th-gen',
                        'description': '12.9-inch Liquid Retina XDR display, M2 chip, 256GB',
                        'price': 1099.99,
                        'compare_at_price': 1199.99,
                        'sku': 'IPADP12-256',
                        'image_url': 'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/ipad-pro-12-11-select-202210_FMT_WHH?wid=2000&hei=2000&fmt=jpeg&qlt=90&.v=1664411160848'
                    },
                    {
                        'name': 'Samsung Galaxy Tab S9 Ultra',
                        'slug': 'samsung-galaxy-tab-s9-ultra',
                        'description': '14.6-inch sAMOLED, Snapdragon 8 Gen 2, 12GB RAM, 256GB',
                        'price': 1199.99,
                        'compare_at_price': 1299.99,
                        'sku': 'SGTS9U-256',
                        'image_url': 'https://images.samsung.com/is/image/samsung/p6pim/levant/2307/gallery/levant-galaxy-tab-s9-ultra-wifi-sm-x910nzaamid-thumb-537640569?$320_320_PNG$'
                    }
                ]
            },
            {
                'name': 'Audio',
                'slug': 'audio',
                'description': 'High-quality audio equipment and accessories',
                'products': [
                    {
                        'name': 'Sony WH-1000XM5 Wireless Headphones',
                        'slug': 'sony-wh-1000xm5',
                        'description': 'Industry-leading noise cancellation with 30-hour battery life',
                        'price': 399.99,
                        'compare_at_price': 449.99,
                        'sku': 'SNY-WH1000XM5',
                        'image_url': 'https://m.media-amazon.com/images/I/71Q1ZJ9qQbL._AC_SL1500_.jpg'
                    },
                    {
                        'name': 'Bose QuietComfort Ultra Headphones',
                        'slug': 'bose-quietcomfort-ultra',
                        'description': 'Premium noise cancelling wireless headphones',
                        'price': 429.99,
                        'compare_at_price': 479.99,
                        'sku': 'BOSE-QC-ULTRA',
                        'image_url': 'https://assets.bose.com/content/dam/Bose_DAM/Web/consumer_electronics/global/products/headphones/qc_ultra_headphones/product_silo_images/qc_ultra_headphone_black_EC_hero.psd/jcr:content/renditions/cq5dam.web.1000.1000.png'
                    }
                ]
            },
            {
                'name': 'Gaming',
                'slug': 'gaming',
                'description': 'Gaming consoles and accessories',
                'products': [
                    {
                        'name': 'PlayStation 5 Console',
                        'slug': 'playstation-5-console',
                        'description': 'Next-gen gaming console with ultra-high speed SSD',
                        'price': 499.99,
                        'compare_at_price': 549.99,
                        'sku': 'PS5-CONSOLE',
                        'image_url': 'https://m.media-amazon.com/images/I/51zC58SIKkL._SL1500_.jpg'
                    },
                    {
                        'name': 'Xbox Series X',
                        'slug': 'xbox-series-x',
                        'description': 'Next-gen gaming console with 1TB SSD',
                        'price': 499.99,
                        'compare_at_price': 549.99,
                        'sku': 'XBSX-1TB',
                        'image_url': 'https://assets.xboxservices.com/assets/0f/9b/0f9b0b6c-6e19-4f67-8c5d-8c0f8e7f8c7d.jpg?n=XBX-CM2001_Super-Hero-1084_1920x1080.jpg'
                    }
                ]
            },
            {
                'name': 'Smart Home',
                'slug': 'smart-home',
                'description': 'Smart home devices and automation',
                'products': [
                    {
                        'name': 'Amazon Echo Dot (5th Gen)',
                        'slug': 'amazon-echo-dot-5th-gen',
                        'description': 'Smart speaker with Alexa - Charcoal',
                        'price': 49.99,
                        'compare_at_price': 59.99,
                        'sku': 'B09B8V1LZ3',
                        'image_url': 'https://m.media-amazon.com/images/I/71Q9c5gcVQL._AC_SL1000_.jpg'
                    },
                    {
                        'name': 'Google Nest Hub (2nd Gen)',
                        'slug': 'google-nest-hub-2nd-gen',
                        'description': '7" Smart Display with Google Assistant',
                        'price': 99.99,
                        'compare_at_price': 129.99,
                        'sku': 'GOOG-NEST-HUB2',
                        'image_url': 'https://store.google.com/us/product/nest_hub_2nd_gen?hl=en-US'
                    }
                ]
            },
            {
                'name': 'Wearables',
                'slug': 'wearables',
                'description': 'Smartwatches and fitness trackers',
                'products': [
                    {
                        'name': 'Apple Watch Series 9',
                        'slug': 'apple-watch-series-9',
                        'description': 'GPS + Cellular, 45mm Midnight Aluminum Case',
                        'price': 429.99,
                        'compare_at_price': 459.99,
                        'sku': 'AW9-45-MID',
                        'image_url': 'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/MT6F3ref_VW_34FR+watch-49-titanium-ultra2_VW_34FR+watch-face-49-au-ultra2-ultra_VW_34FR?wid=2000&hei=2000&fmt=jpeg&qlt=90&.v=1693700681504,1693505954440,1693505954440'
                    },
                    {
                        'name': 'Samsung Galaxy Watch 6 Classic',
                        'slug': 'samsung-galaxy-watch-6-classic',
                        'description': '47mm, Bluetooth, Black',
                        'price': 429.99,
                        'compare_at_price': 459.99,
                        'sku': 'SGW6C-47-BLK',
                        'image_url': 'https://images.samsung.com/is/image/samsung/p6pim/levant/2307/gallery/levant-galaxy-watch6-classic-r960-sm-r965fzkamid-thumb-537640549?$320_320_PNG$'
                    }
                ]
            },
            {
                'name': 'Accessories',
                'slug': 'accessories',
                'description': 'Tech accessories and peripherals',
                'products': [
                    {
                        'name': 'Apple AirTag 4 Pack',
                        'slug': 'apple-airtag-4-pack',
                        'description': 'Keep track of and find your items alongside friends and devices',
                        'price': 99.99,
                        'compare_at_price': 119.99,
                        'sku': 'AIR-TAG-4PK',
                        'image_url': 'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/airtag-4pack-select-202104?wid=2000&hei=2000&fmt=jpeg&qlt=90&.v=1617761669000'
                    },
                    {
                        'name': 'Anker 737 Power Bank',
                        'slug': 'anker-737-power-bank',
                        'description': '24,000mAh Portable Charger with 140W Output',
                        'price': 149.99,
                        'compare_at_price': 179.99,
                        'sku': 'ANK-737-PB',
                        'image_url': 'https://m.media-amazon.com/images/I/61Ih5Y7QR7L._AC_SL1500_.jpg'
                    }
                ]
            }
        ]

        with transaction.atomic():
            for category_data in tech_categories:
                # Create category
                self.stdout.write(f"Creating category: {category_data['name']}")
                category = Category.objects.create(
                    name=category_data['name'],
                    slug=category_data['slug'],
                    description=category_data['description'],
                    is_active=True
                )
                
                # Create products for this category
                for product_data in category_data['products']:
                    self.stdout.write(f"  - Adding product: {product_data['name']}")
                    
                    # Create product
                    product = Product.objects.create(
                        category=category,
                        name=product_data['name'],
                        slug=product_data['slug'],
                        description=product_data['description'],
                        price=product_data['price'],
                        compare_at_price=product_data.get('compare_at_price'),
                        sku=product_data['sku'],
                        is_active=True
                    )
                    
                    # Create product image
                    if 'image_url' in product_data:
                        image = ProductImage.objects.create(
                            image=product_data['image_url'],
                            alt_text=f"{product_data['name']} image"
                        )
                        
                        # Create image mapping
                        ProductImageMapping.objects.create(
                            product=product,
                            image=image,
                            is_primary=True
                        )
            
            self.stdout.write(self.style.SUCCESS('Successfully loaded tech products and categories'))
