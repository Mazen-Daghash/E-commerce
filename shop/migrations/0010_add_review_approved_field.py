from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('shop', '0009_add_productimagemapping_is_primary'),
    ]

    operations = [
        migrations.AddField(
            model_name='review',
            name='approved',
            field=models.BooleanField(default=False, help_text='Whether this review has been approved by an admin'),
        ),
    ]
