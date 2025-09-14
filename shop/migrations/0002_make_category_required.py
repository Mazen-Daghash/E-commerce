from django.db import migrations, models
import mptt.fields

class Migration(migrations.Migration):

    dependencies = [
        ('shop', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='product',
            name='category',
            field=mptt.fields.TreeForeignKey(
                on_delete=models.PROTECT,
                related_name='products',
                to='shop.category',
                help_text='Select a category for this product',
            ),
        ),
    ]
