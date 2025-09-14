import os
from django.core.management.base import BaseCommand
from django.core.files import File
from shop.models import Category, Product, ProductImage

class Command(BaseCommand):
    help = 'Load initial tech product categories with sample products'

    def handle(self, *args, **options):
        # Create main tech categories
        tech = Category.objects.create(
            name='Technology',
            slug='technology',
            description='Latest technology products and gadgets',
            is_active=True
        )
        
        # Create subcategories
        laptops = Category.objects.create(
            name='Laptops',
            slug='laptops',
            parent=tech,
            description='Laptops for work, gaming, and everyday use',
            is_active=True
        )
        
        smartphones = Category.objects.create(
            name='Smartphones',
            slug='smartphones',
            parent=tech,
            description='Latest smartphones and mobile devices',
            is_active=True
        )
        
        tablets = Category.objects.create(
            name='Tablets',
            slug='tablets',
            parent=tech,
            description='Tablets for work and entertainment',
            is_active=True
        )
        
        audio = Category.objects.create(
            name='Audio',
            slug='audio',
            parent=tech,
            description='Headphones, earbuds, and speakers',
            is_active=True
        )
        
        gaming = Category.objects.create(
            name='Gaming',
            slug='gaming',
            parent=tech,
            description='Gaming consoles and accessories',
            is_active=True
        )
        
        smart_home = Category.objects.create(
            name='Smart Home',
            slug='smart-home',
            parent=tech,
            description='Smart home devices and automation',
            is_active=True
        )
        
        wearables = Category.objects.create(
            name='Wearables',
            slug='wearables',
            parent=tech,
            description='Smartwatches and fitness trackers',
            is_active=True
        )
        
        # Laptops
        laptop_products = [
            {
                'name': 'MacBook Pro 16" M2 Max',
                'slug': 'macbook-pro-16-m2-max',
                'description': 'Powerful 16-inch MacBook Pro with M2 Max chip',
                'price': 2499.99,
                'compare_at_price': 2699.99,
                'stock': 25,
                'sku': 'MBP16-M2MAX-1TB',
                'image_urls': [
                    'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/mbp16-spacegray-select-202301?wid=1808&hei=1686&fmt=jpeg&qlt=90&.v=1671304673204',
                ]
            },
            {
                'name': 'Dell XPS 15',
                'slug': 'dell-xps-15',
                'description': 'Premium Windows laptop with 4K OLED display',
                'price': 1999.99,
                'compare_at_price': 2199.99,
                'stock': 30,
                'sku': 'DLL-XPS15-4K',
                'image_urls': [
                    'https://i.dell.com/is/image/DellContent//content/dam/ss2/product-images/dell-client-products/notebooks/xps-notebooks/xps-15-9530/media-gallery/notebook-xps-9530-t-gallery-1.psd?fmt=png-alpha&pscan=auto&scl=1&wid=3000&hei=2000&qlt=100,0&resMode=sharp2&size=3000,2000',
                ]
            },
            {
                'name': 'HP Spectre x360 14"',
                'slug': 'hp-spectre-x360-14',
                'description': 'Convertible laptop with 3:2 OLED display',
                'price': 1699.99,
                'compare_at_price': 1899.99,
                'stock': 20,
                'sku': 'HP-SPECTRE14-1T',
                'image_urls': [
                    'https://ssl-product-images.www8-hp.com/digmedialib/prod/img8000/pic-1000835709.png',
                ]
            },
            {
                'name': 'ASUS ROG Zephyrus G14',
                'slug': 'asus-rog-zephyrus-g14',
                'description': 'Powerful gaming laptop with RTX 4090',
                'price': 2499.99,
                'compare_at_price': 2699.99,
                'stock': 15,
                'sku': 'ASUS-ROG-G14-1T',
                'image_urls': [
                    'https://dlcdnwebimgs.asus.com/gain/e9a2a923-e50f-4f0c-a31b-5d3e8f5acfc7/w800',
                ]
            },
            {
                'name': 'Lenovo ThinkPad X1 Carbon Gen 10',
                'slug': 'lenovo-thinkpad-x1-carbon-gen10',
                'description': 'Business laptop with military-grade durability',
                'price': 1899.99,
                'compare_at_price': 1999.99,
                'stock': 25,
                'sku': 'LEN-X1C10-1T',
                'image_urls': [
                    'https://p3-ofp.static.pub/TP/folder/2023/202302/20230227/ThinkPadX1CarbonGen10_1.jpg',
                ]
            }
        ]
        
        # Smartphones
        phone_products = [
            {
                'name': 'iPhone 15 Pro Max',
                'slug': 'iphone-15-pro-max',
                'description': 'Latest iPhone with A17 Pro chip and titanium design',
                'price': 1199.99,
                'compare_at_price': 1299.99,
                'stock': 50,
                'sku': 'IPH15PROMAX-256',
                'image_urls': [
                    'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/iphone-15-pro-model-unselect-gallery-1-202309?wid=2560&hei=1440&fmt=p-jpg&qlt=80&.v=1693010530907',
                ]
            },
            {
                'name': 'Samsung Galaxy S23 Ultra',
                'slug': 'samsung-galaxy-s23-ultra',
                'description': 'Flagship Android smartphone with 200MP camera',
                'price': 1199.99,
                'compare_at_price': 1299.99,
                'stock': 40,
                'sku': 'SGS23ULTRA-256',
                'image_urls': [
                    'https://images.samsung.com/us/smartphones/galaxy-s23-ultra/images/galaxy-s23-ultra-highlights-kv-mo-720x720.jpg',
                ]
            },
            {
                'name': 'Google Pixel 8 Pro',
                'slug': 'google-pixel-8-pro',
                'description': 'AI-powered smartphone with best-in-class camera',
                'price': 999.99,
                'compare_at_price': 1099.99,
                'stock': 35,
                'sku': 'GGL-PIX8PRO-256',
                'image_urls': [
                    'https://store.google.com/intl/en/googlephone/static/8pro/images/pixel-8-pro/og-image.jpg',
                ]
            },
            {
                'name': 'OnePlus 11',
                'slug': 'oneplus-11',
                'description': 'Flagship killer with Hasselblad camera',
                'price': 799.99,
                'compare_at_price': 899.99,
                'stock': 30,
                'sku': 'OP-11-256',
                'image_urls': [
                    'https://image01.oneplus.net/shop/2023/01/04/11/11/7f0f2d1-2c90-4c3e-a4a2-19d3f1f5c5e2.png',
                ]
            },
            {
                'name': 'Xiaomi 13 Pro',
                'slug': 'xiaomi-13-pro',
                'description': 'Premium Android phone with Leica camera system',
                'price': 999.99,
                'compare_at_price': 1099.99,
                'stock': 25,
                'sku': 'XIA-13PRO-256',
                'image_urls': [
                    'https://i02.appmifile.com/1000_operator/2022/12/12/3a8f2e9d1f7f8d5d3c2b1a0f9e8d7c6b.png',
                ]
            }
        ]
        
        # Tablets
        tablet_products = [
            {
                'name': 'iPad Pro 12.9" M2',
                'slug': 'ipad-pro-12-9-m2',
                'description': 'Professional tablet with M2 chip and Liquid Retina XDR display',
                'price': 1099.99,
                'compare_at_price': 1199.99,
                'stock': 20,
                'sku': 'IPADPRO12-M2',
                'image_urls': [
                    'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/ipad-pro-12-11-select-202210?wid=2000&hei=2000&fmt=jpeg&qlt=90&.v=1664413331358',
                ]
            },
            {
                'name': 'Samsung Galaxy Tab S9 Ultra',
                'slug': 'samsung-galaxy-tab-s9-ultra',
                'description': 'Massive 14.6" AMOLED tablet with S Pen included',
                'price': 1199.99,
                'compare_at_price': 1299.99,
                'stock': 15,
                'sku': 'SGTABS9ULTRA-512',
                'image_urls': [
                    'https://images.samsung.com/us/smartphones/galaxy-tab-s9-ultra/buy/001-galaxy-tab-s9-ultra-5g-wifi-sm-x910-14-6-512gb-graphit-mz-1.jpg',
                ]
            },
            {
                'name': 'Microsoft Surface Pro 9',
                'slug': 'microsoft-surface-pro-9',
                'description': 'Versatile 2-in-1 tablet with Windows 11 Pro',
                'price': 1299.99,
                'compare_at_price': 1399.99,
                'stock': 18,
                'sku': 'MS-SFPRO9-512',
                'image_urls': [
                    'https://cdn-dynmedia-1.microsoft.com/is/image/microsoftcorp/Surface-Pro-9-Platinum-01-1?wid=600&hei=600&fit=crop',
                ]
            },
            {
                'name': 'Lenovo Tab P12 Pro',
                'slug': 'lenovo-tab-p12-pro',
                'description': '12.6" OLED tablet with MediaTek Dimensity chip',
                'price': 899.99,
                'compare_at_price': 999.99,
                'stock': 22,
                'sku': 'LEN-P12PRO-256',
                'image_urls': [
                    'https://p1-ofp.static.pub/TP/folder/2023/202303/20230307/ThinkPadP12Pro_1.jpg',
                ]
            },
            {
                'name': 'Amazon Fire Max 11',
                'slug': 'amazon-fire-max-11',
                'description': 'Affordable 11" tablet with 14-hour battery life',
                'price': 229.99,
                'compare_at_price': 279.99,
                'stock': 40,
                'sku': 'AMZ-FIREMAX11-64',
                'image_urls': [
                    'https://m.media-amazon.com/images/I/71WkDp--tqL._AC_SX679_.jpg',
                ]
            }
        ]
        
        # Audio
        audio_products = [
            {
                'name': 'Sony WH-1000XM5',
                'slug': 'sony-wh-1000xm5',
                'description': 'Premium noise-canceling wireless headphones',
                'price': 399.99,
                'compare_at_price': 449.99,
                'stock': 30,
                'sku': 'SONY-WH1000XM5',
                'image_urls': [
                    'https://m.media-amazon.com/images/I/61uEWC4Aq9L._AC_SX679_.jpg',
                ]
            },
            {
                'name': 'Apple AirPods Max',
                'slug': 'apple-airpods-max',
                'description': 'High-fidelity audio with spatial audio',
                'price': 549.99,
                'compare_at_price': 599.99,
                'stock': 25,
                'sku': 'APPLE-AIRPODSMAX',
                'image_urls': [
                    'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/airpods-max-hero-select-202011_FMT_WHH?wid=2000&hei=2000&fmt=jpeg&qlt=90&.v=1633982518000',
                ]
            },
            {
                'name': 'Bose QuietComfort Earbuds II',
                'slug': 'bose-quietcomfort-earbuds-ii',
                'description': 'True wireless earbuds with noise cancellation',
                'price': 299.99,
                'compare_at_price': 349.99,
                'stock': 35,
                'sku': 'BOSE-QCEBUD2',
                'image_urls': [
                    'https://assets.bose.com/content/dam/Bose_DAM/Web/consumer_electronics/global/products/headphones/qc_earbuds_ii/pdp/black/QC-Earbuds-II-PDP-07-Desktop.jpg',
                ]
            },
            {
                'name': 'Sony SRS-XB43',
                'slug': 'sony-srs-xb43',
                'description': 'Extra bass portable Bluetooth speaker',
                'price': 249.99,
                'compare_at_price': 279.99,
                'stock': 20,
                'sku': 'SONY-SRSXB43',
                'image_urls': [
                    'https://m.media-amazon.com/images/I/71OZYiQv8BL._AC_SX679_.jpg',
                ]
            },
            {
                'name': 'JBL Charge 5',
                'slug': 'jbl-charge-5',
                'description': 'Portable Bluetooth speaker with power bank',
                'price': 179.99,
                'compare_at_price': 199.99,
                'stock': 40,
                'sku': 'JBL-CHARGE5',
                'image_urls': [
                    'https://www.jbl.com/on/demandware.static/-/Sites-masterCatalog_Harman/default/dw5c4f4f3d/JBL_Charge5_Hero_020_x1.png',
                ]
            }
        ]
        
        # Gaming
        gaming_products = [
            {
                'name': 'PlayStation 5',
                'slug': 'playstation-5',
                'description': 'Next-gen gaming console with 4K 120fps support',
                'price': 499.99,
                'compare_at_price': 549.99,
                'stock': 15,
                'sku': 'SONY-PS5-DISC',
                'image_urls': [
                    'https://gmedia.playstation.com/is/image/SIEPDC/ps5-product-thumbnail-01-en-14sep21?$facebook$',
                ]
            },
            {
                'name': 'Xbox Series X',
                'slug': 'xbox-series-x',
                'description': 'Most powerful Xbox with 4K gaming',
                'price': 499.99,
                'compare_at_price': 549.99,
                'stock': 20,
                'sku': 'MS-XBSX-1TB',
                'image_urls': [
                    'https://compass-ssl.xbox.com/assets/b9/0a/b90ad58f-9950-44a7-87fa-1ee8f0b6a90e.jpg?n=XBX-CVP-Visual-0_New-0_0_02_1600x600_02.jpg',
                ]
            },
            {
                'name': 'Nintendo Switch OLED',
                'slug': 'nintendo-switch-oled',
                'description': 'Handheld console with vibrant 7" OLED screen',
                'price': 349.99,
                'compare_at_price': 399.99,
                'stock': 25,
                'sku': 'NIN-SWITCH-OLED',
                'image_urls': [
                    'https://m.media-amazon.com/images/I/71iQ4rZjltL._AC_SX679_.jpg',
                ]
            },
            {
                'name': 'Steam Deck 512GB',
                'slug': 'steam-deck-512gb',
                'description': 'Handheld gaming PC by Valve',
                'price': 649.99,
                'compare_at_price': 699.99,
                'stock': 10,
                'sku': 'VALVE-STEAMDECK512',
                'image_urls': [
                    'https://cdn.cloudflare.steamstatic.com/steam/deals/steamdeck/steamdeck_hero_01.jpg',
                ]
            },
            {
                'name': 'Logitech G Pro X Superlight',
                'slug': 'logitech-g-pro-x-superlight',
                'description': 'Ultra-lightweight gaming mouse',
                'price': 159.99,
                'compare_at_price': 179.99,
                'stock': 30,
                'sku': 'LOG-GPROX-SUPERLIGHT',
                'image_urls': [
                    'https://resource.logitechg.com/w_1800,c_limit,f_auto,dpr_1.0/q_auto/f_auto/d_transparent.ms-transparent/image/sample.png?v=1',
                ]
            }
        ]
        
        # Smart Home
        smart_home_products = [
            {
                'name': 'Amazon Echo Show 15',
                'slug': 'amazon-echo-show-15',
                'description': '15.6" smart display with Fire TV built-in',
                'price': 249.99,
                'compare_at_price': 279.99,
                'stock': 20,
                'sku': 'AMZ-ECHOS15',
                'image_urls': [
                    'https://m.media-amazon.com/images/I/61iE0vQJqqL._AC_SX679_.jpg',
                ]
            },
            {
                'name': 'Google Nest Hub (2nd Gen)',
                'slug': 'google-nest-hub-2nd-gen',
                'description': 'Smart display with sleep sensing',
                'price': 99.99,
                'compare_at_price': 129.99,
                'stock': 30,
                'sku': 'GOOG-NESTHUB2',
                'image_urls': [
                    'https://store.google.com/intl/en/googlehome/images/nest-hub-2/og-image.png',
                ]
            },
            {
                'name': 'Philips Hue White and Color Ambiance Starter Kit',
                'slug': 'philips-hue-starter-kit',
                'description': 'Smart LED lighting system with hub',
                'price': 199.99,
                'compare_at_price': 229.99,
                'stock': 25,
                'sku': 'PHILIPS-HUE-KIT',
                'image_urls': [
                    'https://www.philips-hue.com/content/dam/hue/global/products/lighting/indoor-lights/white-and-color-ambiance/philips-hue-white-and-color-ambiance-starter-kit/e26/e26-white-ambiance-color-ambiance-starter-kit-01.png',
                ]
            },
            {
                'name': 'Ring Video Doorbell Pro 2',
                'slug': 'ring-video-doorbell-pro-2',
                'description': 'Wired video doorbell with 3D motion detection',
                'price': 249.99,
                'compare_at_price': 279.99,
                'stock': 18,
                'sku': 'RING-DOORBELL-PRO2',
                'image_urls': [
                    'https://m.media-amazon.com/images/I/51U6QvGg5oL._AC_SX679_.jpg',
                ]
            },
            {
                'name': 'Nest Learning Thermostat',
                'slug': 'nest-learning-thermostat',
                'description': 'Smart thermostat that learns your schedule',
                'price': 249.99,
                'compare_at_price': 279.99,
                'stock': 15,
                'sku': 'GOOG-NEST-THERM',
                'image_urls': [
                    'https://store.google.com/intl/en/nest/images/products/nest-thermostat/hero.jpg',
                ]
            }
        ]
        
        # Wearables
        wearable_products = [
            {
                'name': 'Apple Watch Series 9',
                'slug': 'apple-watch-series-9',
                'description': 'Advanced smartwatch with health features',
                'price': 399.99,
                'compare_at_price': 449.99,
                'stock': 25,
                'sku': 'APPLE-WATCH-S9',
                'image_urls': [
                    'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/MT6U3ref_VW_34FR+watch-49-titanium-ultra2_VW_34FR+watch-face-49-alpine-ultra2_VW_34FR?wid=2000&hei=2000&fmt=jpeg&qlt=90&.v=1693594621504',
                ]
            },
            {
                'name': 'Samsung Galaxy Watch 6 Classic',
                'slug': 'samsung-galaxy-watch-6-classic',
                'description': 'Premium smartwatch with rotating bezel',
                'price': 369.99,
                'compare_at_price': 399.99,
                'stock': 20,
                'sku': 'SGWATCH6-CLASSIC',
                'image_urls': [
                    'https://images.samsung.com/us/smartphones/galaxy-watch6-classic/buy/001-galaxy-watch6-classic-47mm-silver-mo-qr-600x600.jpg',
                ]
            },
            {
                'name': 'Fitbit Charge 6',
                'slug': 'fitbit-charge-6',
                'description': 'Advanced fitness tracker with Google apps',
                'price': 159.99,
                'compare_at_price': 179.99,
                'stock': 35,
                'sku': 'FITBIT-CHARGE6',
                'image_urls': [
                    'https://i.ytimg.com/vi/example/maxresdefault.jpg',
                ]
            },
            {
                'name': 'Garmin Forerunner 955',
                'slug': 'garmin-forerunner-955',
                'description': 'Premium GPS running smartwatch',
                'price': 499.99,
                'compare_at_price': 549.99,
                'stock': 15,
                'sku': 'GARMIN-FR955',
                'image_urls': [
                    'https://www.garmin.com/en-US/p/772769',
                ]
            },
            {
                'name': 'Oura Ring (Gen 3)',
                'slug': 'oura-ring-gen3',
                'description': 'Advanced sleep and activity tracking ring',
                'price': 299.99,
                'compare_at_price': 349.99,
                'stock': 20,
                'sku': 'OURA-RING3',
                'image_urls': [
                    'https://ouraring.com/cdn/shop/files/oura_ring_hero_black_1x1_1_1024x1024.jpg?v=1630436649',
                ]
            }
        ]
        
        # Function to create products with images
        def create_products(products, category):
            for product_data in products:
                # Remove image_urls before creating the product
                image_urls = product_data.pop('image_urls', [])
                product = Product.objects.create(category=category, **product_data)
                
                # Add images to the product
                for i, image_url in enumerate(image_urls):
                    ProductImage.objects.create(
                        product=product,
                        image=image_url,
                        alt_text=f"{product.name} - Image {i+1}",
                        is_primary=(i == 0)
                    )
        
        # Create products for each category
        create_products(laptop_products, laptops)
        create_products(phone_products, smartphones)
        create_products(tablet_products, tablets)
        create_products(audio_products, audio)
        create_products(gaming_products, gaming)
        create_products(smart_home_products, smart_home)
        create_products(wearable_products, wearables)
        
        self.stdout.write(self.style.SUCCESS('Successfully loaded all categories and products!'))
