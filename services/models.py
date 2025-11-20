from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator
import uuid
from datetime import timedelta

class Category(models.Model):
    name = models.CharField(max_length=255, verbose_name="Название")
    slug = models.SlugField(unique=True, verbose_name="Slug")
    
    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ['name']
    
    def __str__(self):
        return self.name

class Tag(models.Model):
    name = models.CharField(max_length=255, verbose_name="Название")
    slug = models.SlugField(unique=True, verbose_name="Slug")
    
    class Meta:
        verbose_name = "Тег"
        verbose_name_plural = "Теги"
        ordering = ['name']
    
    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=255, verbose_name="Название")
    description = models.TextField(blank=True, verbose_name="Описание")
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name="Цена"
    )
    image = models.ImageField(
        upload_to='products/', 
        blank=True, 
        null=True, 
        verbose_name="Изображение"
    )
    image_url = models.URLField(blank=True, null=True, verbose_name="URL изображения")
    category = models.ForeignKey(
        Category, 
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Категория"
    )
    tags = models.ManyToManyField(Tag, blank=True, verbose_name="Теги")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    is_deleted = models.BooleanField(default=False, verbose_name="Удалено")
    
    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    def get_image_url(self):
        """Возвращает URL изображения - сначала из image_url, потом из image"""
        if self.image_url:
            return self.image_url
        elif self.image:
            return self.image.url
        return None

class Cart(models.Model):
    user_session = models.CharField(max_length=100, unique=True, verbose_name="Сессия пользователя")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    
    class Meta:
        verbose_name = "Корзина"
        verbose_name_plural = "Корзины"
    
    def __str__(self):
        return f"Корзина {self.user_session}"
    
    def get_total_price(self):
        try:
            return sum(item.get_total_price() for item in self.items.all())
        except:
            return 0
    
    def get_total_quantity(self):
        try:
            return sum(item.quantity for item in self.items.all())
        except:
            return 0

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items', verbose_name="Корзина")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="Товар")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Количество")
    
    class Meta:
        verbose_name = "Элемент корзины"
        verbose_name_plural = "Элементы корзины"
        unique_together = ['cart', 'product']
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
    
    def get_total_price(self):
        try:
            return self.product.price * self.quantity
        except:
            return 0

class Order(models.Model):
    ORDER_STATUS = [
        ('pending', 'Ожидает обработки'),
        ('processing', 'В обработке'),
        ('shipped', 'Отправлен'),
        ('delivered', 'Доставлен'),
        ('cancelled', 'Отменен'),
    ]
    
    order_number = models.CharField(max_length=100, unique=True, verbose_name="Номер заказа")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    delivery_address = models.TextField(verbose_name="Адрес доставки")
    phone = models.CharField(max_length=20, verbose_name="Телефон")
    full_name = models.CharField(max_length=255, verbose_name="ФИО клиента")
    email = models.EmailField(verbose_name="Email")
    status = models.CharField(max_length=20, choices=ORDER_STATUS, default='pending', verbose_name="Статус")
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Общая сумма")
    

    processed_at = models.DateTimeField(null=True, blank=True, verbose_name="Время обработки")
    shipped_at = models.DateTimeField(null=True, blank=True, verbose_name="Время отправки")
    estimated_delivery = models.DateTimeField(null=True, blank=True, verbose_name="Предполагаемая доставка")
    delivered_at = models.DateTimeField(null=True, blank=True, verbose_name="Время доставки")
    
    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Заказ #{self.order_number} - {self.full_name}"
    
    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = str(uuid.uuid4())[:8].upper()
        
 
        if self.pk:
            old_status = Order.objects.get(pk=self.pk).status
            if old_status != self.status:
                if self.status == 'processing' and not self.processed_at:
                    self.processed_at = timezone.now()
                elif self.status == 'shipped' and not self.shipped_at:
                    self.shipped_at = timezone.now()
        
                    self.estimated_delivery = timezone.now() + timedelta(days=5)
                elif self.status == 'delivered' and not self.delivered_at:
                    self.delivered_at = timezone.now()
        
        super().save(*args, **kwargs)
    
    def get_delivery_timeline(self):
        """Возвращает временную шкалу доставки"""
        timeline = []
        
        
        timeline.append({
            'event': 'Заказ создан',
            'date': self.created_at,
            'completed': True,
            'current': False
        })
        
      
        timeline.append({
            'event': 'Обработка заказа',
            'date': self.processed_at,
            'completed': self.status in ['processing', 'shipped', 'delivered'],
            'current': self.status == 'processing'
        })
        
      
        timeline.append({
            'event': 'Заказ отправлен',
            'date': self.shipped_at,
            'completed': self.status in ['shipped', 'delivered'],
            'current': self.status == 'shipped'
        })
        
 
        timeline.append({
            'event': 'Заказ доставлен',
            'date': self.delivered_at or self.estimated_delivery,
            'completed': self.status == 'delivered',
            'current': self.status == 'delivered',
            'is_estimated': not self.delivered_at
        })
        
        return timeline
    
    def get_delivery_status_text(self):
        """Возвращает текстовое описание статуса доставки"""
        status_texts = {
            'pending': 'Ожидает обработки',
            'processing': 'В обработке',
            'shipped': f'Отправлен {self.shipped_at.strftime("%d.%m.%Y") if self.shipped_at else ""}',
            'delivered': f'Доставлен {self.delivered_at.strftime("%d.%m.%Y") if self.delivered_at else ""}',
            'cancelled': 'Отменен'
        }
        return status_texts.get(self.status, 'Неизвестный статус')
    
    def get_remaining_delivery_time(self):
        """Возвращает оставшееся время до доставки"""
        if self.status == 'delivered':
            return "Доставлен"
        elif self.estimated_delivery:
            now = timezone.now()
            if self.estimated_delivery > now:
                delta = self.estimated_delivery - now
                days = delta.days
                if days > 0:
                    return f"Осталось {days} дней"
                else:
                    hours = delta.seconds // 3600
                    return f"Осталось {hours} часов"
            else:
                return "Доставка задерживается"
        return "Время доставки рассчитывается"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name="Заказ")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="Товар")
    quantity = models.PositiveIntegerField(verbose_name="Количество")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена за единицу")
    discount = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=0.0,
        verbose_name="Скидка (%)"
    )
    
    class Meta:
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
    
    def get_total_price(self):
        price = self.price * (1 - self.discount / 100)
        return price * self.quantity