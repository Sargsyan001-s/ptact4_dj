from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse

SERVICES = [
    {'id': 1, 'name': 'Разработка веб-приложения', 'price': 150000},
    {'id': 2, 'name': 'Дизайн интерфейса', 'price': 60000},
    {'id': 3, 'name': 'Техническая поддержка', 'price': 25000},
]

def service_list(request):
    return render(request, 'services/list.html', {'services': SERVICES})

def service_detail(request, service_id):
    service = next((s for s in SERVICES if s['id'] == service_id), None)
    if not service:
        return HttpResponse("Услуга не найдена", status=404)
    return render(request, 'services/detail.html', {'service': service})

def service_edit(request, service_id):
    service = next((s for s in SERVICES if s['id'] == service_id), None)
    if not service:
        return HttpResponse("Услуга не найдена", status=404)

    if request.method == 'POST':
        service['name'] = request.POST.get('name', service['name'])
        try:
            service['price'] = int(request.POST.get('price', service['price']))
        except (ValueError, TypeError):
            pass  
        return HttpResponseRedirect(reverse('services:service_detail', args=[service_id]))

    return render(request, 'services/edit.html', {'service': service})

def account(request):
    return HttpResponse("<h1>Личный кабинет</h1><p>Здесь будет профиль пользователя.</p>")

def settings(request):
    return HttpResponse("<h1>Настройки аккаунта</h1><p>Изменение email, пароля и уведомлений.</p>")

def cart(request):
    return HttpResponse("<h1>Корзина услуг</h1><p>Список выбранных услуг для заказа.</p>")