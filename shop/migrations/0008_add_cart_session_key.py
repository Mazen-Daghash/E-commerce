from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('shop', '0007_add_category_is_active'),
    ]

    operations = [
        migrations.AddField(
            model_name='cart',
            name='session_key',
            field=models.CharField(
                max_length=40,
                default=models.UUIDField(default=models.UUIDField().default).default,
                unique=True,
                db_index=True
            ),
        ),
    ]
