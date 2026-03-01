from django import forms
from .models import Review, Order


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'text']
        widgets = {
            'rating': forms.RadioSelect(choices=[(i, f'{i}★') for i in range(1, 6)]),
            'text': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Ваш отзыв...'}),
        }
        labels = {'rating': 'Оценка', 'text': 'Отзыв'}


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['first_name', 'last_name', 'email', 'phone', 'address', 'comment']
        widgets = {
            'first_name': forms.TextInput(attrs={'placeholder': 'Имя'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Фамилия'}),
            'email': forms.EmailInput(attrs={'placeholder': 'email@example.com'}),
            'phone': forms.TextInput(attrs={'placeholder': '+7 (___) ___-__-__'}),
            'address': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Город, улица, дом, квартира, индекс'
            }),
            'comment': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Комментарий к заказу (необязательно)'}),
        }


class SearchForm(forms.Form):
    q = forms.CharField(required=False, widget=forms.TextInput(
        attrs={'placeholder': 'Поиск игр...', 'class': 'search-input'}))
