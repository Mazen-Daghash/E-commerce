from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('shop', '0011_alter_cart_session_key'),
    ]

    operations = [
        migrations.AddField(
            model_name='order',
            name='total_price',
            field=models.DecimalField(decimal_places=2, default=0, max_digits=10),
        ),
    ]
