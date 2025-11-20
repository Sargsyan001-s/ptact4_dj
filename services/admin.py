from django.contrib import admin
from .models import Category, Tag, Product, Cart, CartItem, Order, OrderItem
from django.utils import timezone
from datetime import timedelta

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'full_name', 'total_price', 'status', 'created_at', 'estimated_delivery']
    list_filter = ['status', 'created_at']
    readonly_fields = ['order_number', 'created_at', 'total_price']
    actions = ['mark_processing', 'mark_shipped', 'mark_delivered']
    
    def mark_processing(self, request, queryset):
        queryset.update(status='processing', processed_at=timezone.now())
    mark_processing.short_description = "Перевести в статус 'В обработке'"
    
    def mark_shipped(self, request, queryset):
        queryset.update(status='shipped', shipped_at=timezone.now(), estimated_delivery=timezone.now() + timedelta(days=5))
    mark_shipped.short_description = "Перевести в статус 'Отправлен'"
    
    def mark_delivered(self, request, queryset):
        queryset.update(status='delivered', delivered_at=timezone.now())
    mark_delivered.short_description = "Перевести в статус 'Доставлен'"

admin.site.register(Category)
admin.site.register(Tag)
admin.site.register(Product)
admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(OrderItem)