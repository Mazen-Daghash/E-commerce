from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('shop', '0005_alter_product_category'),
    ]

    operations = [
        migrations.AddField(
            model_name='sitesettings',
            name='new_arrivals_duration_days',
            field=models.PositiveIntegerField(default=1, help_text='Number of days a product is considered \'new\' after being added'),
        ),
    ]
