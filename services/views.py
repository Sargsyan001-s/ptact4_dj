from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db import transaction
import json
from .models import Product, Category, Tag, Cart, CartItem, Order, OrderItem
from .forms import OrderForm

def get_or_create_cart(request):
    """Получить или создать корзину для сессии"""
    session_key = request.session.session_key
    if not session_key:
        request.session.create()
        session_key = request.session.session_key
    
    cart, created = Cart.objects.get_or_create(user_session=session_key)
    return cart

def home(request):
    """Главная страница для пользователей"""
    products = Product.objects.filter(is_deleted=False)

    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)
    
    tag_id = request.GET.get('tag')
    if tag_id:
        products = products.filter(tags__id=tag_id)
    
    categories = Category.objects.all()
    tags = Tag.objects.all()
    
    try:
        selected_category = int(category_id) if category_id else None
    except (ValueError, TypeError):
        selected_category = None
    
    try:
        selected_tag = int(tag_id) if tag_id else None
    except (ValueError, TypeError):
        selected_tag = None

    cart = get_or_create_cart(request)
    cart_items_count = cart.get_total_quantity()
    
    context = {
        'products': products,
        'categories': categories,
        'tags': tags,
        'selected_category': selected_category,
        'selected_tag': selected_tag,
        'cart_items_count': cart_items_count,
    }
    return render(request, 'services/home.html', context)

def product_detail(request, pk):
    """Детальная страница товара для пользователей"""
    product = get_object_or_404(Product, pk=pk, is_deleted=False)
    

    related_products = Product.objects.filter(
        tags__in=product.tags.all(),
        is_deleted=False
    ).exclude(id=product.id).distinct()[:4]
    
    cart = get_or_create_cart(request)
    cart_items_count = cart.get_total_quantity()
    
    context = {
        'product': product,
        'related_products': related_products,
        'cart_items_count': cart_items_count,
    }
    return render(request, 'services/product_detail.html', context)

@require_POST
def add_to_cart(request):
    """Добавить товар в корзину"""
    try:
        product_id = request.POST.get('product_id')
        quantity = int(request.POST.get('quantity', 1))
        
        print(f"DEBUG: Adding product {product_id}, quantity {quantity}") 
        
        if not product_id:
            messages.error(request, 'Не указан ID товара')
            return redirect('services:home')
        
        product = get_object_or_404(Product, id=product_id, is_deleted=False)
        cart = get_or_create_cart(request)
        
    
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity}
        )
        
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        
        print(f"DEBUG: Cart item created: {created}, quantity: {cart_item.quantity}")  
        
        messages.success(request, f'Товар "{product.name}" успешно добавлен в корзину!')
        
        return redirect('services:cart')
    
    except Exception as e:
        print(f"ERROR adding to cart: {e}")
        messages.error(request, f'Ошибка при добавлении товара в корзину: {str(e)}')
        return redirect('services:home')

def cart(request):
    """Страница корзины"""
    cart = get_or_create_cart(request)
    cart_items = cart.items.select_related('product').all()
    total_price = cart.get_total_price()
    cart_items_count = cart.get_total_quantity()
    
    order_form = OrderForm()
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
        'total_price': total_price,
        'cart_items_count': cart_items_count,
        'order_form': order_form,
    }
    return render(request, 'services/cart.html', context)

@require_POST
def create_order(request):
    """Создание заказа из корзины"""
    try:
        cart = get_or_create_cart(request)
        cart_items = cart.items.select_related('product').all()
        
        print(f"DEBUG: Creating order, cart items: {len(cart_items)}")  
        
        if not cart_items:
            messages.error(request, 'Ваша корзина пуста')
            return redirect('services:cart')
        
        form = OrderForm(request.POST)
        print(f"DEBUG: Form data: {request.POST}")  
        
        if form.is_valid():
            print("DEBUG: Form is valid") 
            
            with transaction.atomic():
              
                order = form.save(commit=False)
                order.total_price = cart.get_total_price()
                order.save()
                
                print(f"DEBUG: Order created: {order.order_number}") 
                
              
                for cart_item in cart_items:
                    OrderItem.objects.create(
                        order=order,
                        product=cart_item.product,
                        quantity=cart_item.quantity,
                        price=cart_item.product.price,
                        discount=0.0
                    )
                    print(f"DEBUG: Order item created: {cart_item.product.name}")  
                
            
                cart.items.all().delete()
                print("DEBUG: Cart cleared") 
                
                messages.success(request, f'Заказ #{order.order_number} успешно создан! Мы свяжемся с вами в ближайшее время.')
                return redirect('services:order_success', order_id=order.id)
        
        else:
            print(f"DEBUG: Form errors: {form.errors}")  
            
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
            return redirect('services:cart')
    
    except Exception as e:
        print(f"ERROR creating order: {e}") 
        import traceback
        print(f"DEBUG: Traceback: {traceback.format_exc()}")  
        messages.error(request, f'Произошла ошибка при создании заказа: {str(e)}')
        return redirect('services:cart')

def order_success(request, order_id):
    """Страница успешного оформления заказа"""
    order = get_object_or_404(Order, id=order_id)
    cart = get_or_create_cart(request)
    cart_items_count = cart.get_total_quantity()
    
    context = {
        'order': order,
        'cart_items_count': cart_items_count,
    }
    return render(request, 'services/order_success.html', context)

def deliveries(request):
    """Страница отслеживания доставок"""
  
    orders = Order.objects.all().order_by('-created_at')
    
    cart = get_or_create_cart(request)
    cart_items_count = cart.get_total_quantity()
    

    total_orders = orders.count()
    pending_orders = orders.filter(status='pending').count()
    processing_orders = orders.filter(status='processing').count()
    shipped_orders = orders.filter(status='shipped').count()
    delivered_orders = orders.filter(status='delivered').count()
    
    context = {
        'orders': orders,
        'cart_items_count': cart_items_count,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'processing_orders': processing_orders,
        'shipped_orders': shipped_orders,
        'delivered_orders': delivered_orders,
    }
    return render(request, 'services/deliveries.html', context)

def account(request):
    """Личный кабинет пользователя"""
    cart = get_or_create_cart(request)
    cart_items_count = cart.get_total_quantity()
 
    user_orders = Order.objects.all().order_by('-created_at')[:5]
    
    context = {
        'cart_items_count': cart_items_count,
        'user_orders': user_orders,
    }
    return render(request, 'services/account.html', context)

@require_POST
def update_cart_item(request):
    """Обновить количество товара в корзине (AJAX)"""
    try:
        data = json.loads(request.body)
        item_id = data.get('item_id')
        quantity = int(data.get('quantity', 1))
        
        cart_item = get_object_or_404(CartItem, id=item_id, cart=get_or_create_cart(request))
        
        if quantity <= 0:
            cart_item.delete()
            action = 'removed'
        else:
            cart_item.quantity = quantity
            cart_item.save()
            action = 'updated'
        
        cart = get_or_create_cart(request)
        total_price = cart.get_total_price()
        cart_items_count = cart.get_total_quantity()
        
        return JsonResponse({
            'success': True,
            'action': action,
            'total_price': str(total_price),
            'cart_items_count': cart_items_count
        })
    
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'Ошибка при обновлении корзины'
        })

@require_POST
def remove_from_cart(request):
    """Удалить товар из корзины (AJAX)"""
    try:
        data = json.loads(request.body)
        item_id = data.get('item_id')
        
        cart_item = get_object_or_404(CartItem, id=item_id, cart=get_or_create_cart(request))
        product_name = cart_item.product.name
        cart_item.delete()
        
        cart = get_or_create_cart(request)
        total_price = cart.get_total_price()
        cart_items_count = cart.get_total_quantity()
        
        return JsonResponse({
            'success': True,
            'message': f'Товар "{product_name}" удален из корзины',
            'total_price': str(total_price),
            'cart_items_count': cart_items_count
        })
    
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'Ошибка при удалении товара из корзины'
        })