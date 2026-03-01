from django.urls import path
from . import views

app_name = 'store'

urlpatterns = [
    path('', views.index, name='index'),
    path('catalog/', views.catalog, name='catalog'),
    path('catalog/<slug:slug>/', views.category_view, name='category'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),

    path('cart/', views.cart, name='cart'),
    path('cart/add/<int:pk>/', views.cart_add, name='cart_add'),
    path('cart/remove/<int:pk>/', views.cart_remove, name='cart_remove'),
    path('cart/update/<int:pk>/', views.cart_update, name='cart_update'),

    path('checkout/', views.checkout, name='checkout'),
    path('order/<int:pk>/success/', views.order_success, name='order_success'),
    path('order/<int:pk>/payment/', views.payment_stub, name='payment_stub'),
    path('order/<int:pk>/', views.order_detail, name='order_detail'),

    path('profile/', views.profile, name='profile'),
    path('register/', views.register, name='register'),

    path('about/', views.about, name='about'),
    path('contacts/', views.contacts, name='contacts'),
]
