from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('services', '0004_add_email_to_order'),
    ]

    operations = [
        migrations.AddField(
            model_name='order',
            name='total_price',
            field=models.DecimalField(decimal_places=2, default=0, max_digits=10, verbose_name='Общая сумма'),
        ),
    ]