from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('services', '0005_add_total_price_to_order'),
    ]

    operations = [
        migrations.AddField(
            model_name='orderitem',
            name='price',
            field=models.DecimalField(decimal_places=2, default=0, max_digits=10, verbose_name='Цена за единицу'),
        ),
    ]