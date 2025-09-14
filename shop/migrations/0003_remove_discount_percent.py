from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('shop', '0002_make_category_required'),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
                -- Check if the column exists
                SELECT name FROM sqlite_master WHERE type='table' AND name='shop_product';
                
                -- Create a temporary table without the discount_percent column
                CREATE TEMPORARY TABLE temp_product AS 
                SELECT id, name, slug, description, price, compare_at_price, cost_price, 
                       sku, barcode, date_added, image, stock, low_stock_threshold, 
                       weight, is_featured, is_active, status, sale_percentage, 
                       meta_title, meta_description, meta_keywords, created_at, 
                       updated_at, category_id 
                FROM shop_product;
                
                -- Drop the original table
                DROP TABLE shop_product;
                
                -- Rename the temporary table
                ALTER TABLE temp_product RENAME TO shop_product;
                
                -- Recreate indexes
                CREATE INDEX shop_product_category_id_14d7eea8 ON shop_product (category_id);
            """,
            reverse_sql="""
                -- Create a temporary table with the discount_percent column
                CREATE TEMPORARY TABLE temp_product AS 
                SELECT id, name, slug, description, price, compare_at_price, cost_price, 
                       sku, barcode, date_added, image, stock, low_stock_threshold, 
                       weight, is_featured, is_active, status, sale_percentage, 
                       meta_title, meta_description, meta_keywords, created_at, 
                       updated_at, category_id, 
                       NULL as discount_percent 
                FROM shop_product;
                
                -- Drop the original table
                DROP TABLE shop_product;
                
                -- Rename the temporary table
                ALTER TABLE temp_product RENAME TO shop_product;
                
                -- Recreate indexes
                CREATE INDEX shop_product_category_id_14d7eea8 ON shop_product (category_id);
            """
        ),
    ]
