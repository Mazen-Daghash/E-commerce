from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('shop', '0006_add_new_arrivals_duration_days'),
    ]

    operations = [
        migrations.AddField(
            model_name='category',
            name='is_active',
            field=models.BooleanField(default=True),
        ),
    ]
