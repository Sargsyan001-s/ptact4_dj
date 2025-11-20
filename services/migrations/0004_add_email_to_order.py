from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('services', '0003_cart_product_image_url_cartitem'),
    ]

    operations = [
        migrations.AddField(
            model_name='order',
            name='email',
            field=models.EmailField(default='default@example.com', max_length=254, verbose_name='Email'),
        ),
    ]