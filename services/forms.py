from django import forms
from .models import Product, Category, Tag, Order, CartItem
import uuid

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'description', 'price', 'image', 'image_url', 'category', 'tags']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Описание товара...'}),
            'name': forms.TextInput(attrs={'placeholder': 'Название товара...'}),
            'price': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
        }

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'slug']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Название категории...'}),
            'slug': forms.TextInput(attrs={'placeholder': 'slug-категории...'}),
        }

class TagForm(forms.ModelForm):
    class Meta:
        model = Tag
        fields = ['name', 'slug']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Название тега...'}),
            'slug': forms.TextInput(attrs={'placeholder': 'slug-тега...'}),
        }

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['full_name', 'email', 'phone', 'delivery_address']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'placeholder': 'Иванов Иван Иванович',
                'class': 'form-input'
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'example@mail.ru',
                'class': 'form-input',
                'required': 'required'
            }),
            'phone': forms.TextInput(attrs={
                'placeholder': '+7 (999) 123-45-67',
                'class': 'form-input'
            }),
            'delivery_address': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Город, улица, дом, квартира...',
                'class': 'form-input'
            }),
        }
        labels = {
            'full_name': 'ФИО',
            'email': 'Email',
            'phone': 'Телефон',
            'delivery_address': 'Адрес доставки',
        }
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if len(phone) < 5:
            raise forms.ValidationError('Введите корректный номер телефона')
        return phone
    
    def clean_full_name(self):
        full_name = self.cleaned_data.get('full_name')
        if len(full_name) < 2:
            raise forms.ValidationError('Введите корректное ФИО')
        return full_name