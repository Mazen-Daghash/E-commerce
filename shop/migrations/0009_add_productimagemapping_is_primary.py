from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('shop', '0008_add_cart_session_key'),
    ]

    operations = [
        migrations.AddField(
            model_name='productimagemapping',
            name='is_primary',
            field=models.BooleanField(default=False),
        ),
    ]
