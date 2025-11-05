from django.urls import path
from . import views

app_name = 'services'

urlpatterns = [
    path('', views.service_list, name='service_list'),
    path('<int:service_id>/', views.service_detail, name='service_detail'),
    path('<int:service_id>/edit/', views.service_edit, name='service_edit'),
    path('account/', views.account, name='account'),
    path('account/settings/', views.settings, name='settings'),
    path('cart/', views.cart, name='cart'),
]