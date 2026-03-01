from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


class Category(models.Model):
    name = models.CharField('Название', max_length=200)
    slug = models.SlugField('URL-имя', unique=True)
    description = models.TextField('Описание', blank=True)
    image = models.ImageField('Изображение', upload_to='categories/', blank=True, null=True)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('store:category', kwargs={'slug': self.slug})


class Product(models.Model):
    AGE_CHOICES = [
        ('3+', '3+'), ('6+', '6+'), ('8+', '8+'),
        ('10+', '10+'), ('12+', '12+'), ('14+', '14+'), ('18+', '18+'),
    ]

    category = models.ForeignKey(Category, on_delete=models.PROTECT,
                                 related_name='products', verbose_name='Категория')
    name = models.CharField('Название', max_length=300)
    slug = models.SlugField('URL-имя', unique=True)
    description = models.TextField('Описание')
    image = models.ImageField('Изображение', upload_to='products/', blank=True, null=True)
    price = models.DecimalField('Цена', max_digits=10, decimal_places=2)
    old_price = models.DecimalField('Старая цена', max_digits=10, decimal_places=2,
                                    blank=True, null=True)
    stock = models.PositiveIntegerField('На складе', default=0)
    players_min = models.PositiveSmallIntegerField('Мин. игроков', default=2)
    players_max = models.PositiveSmallIntegerField('Макс. игроков', default=4)
    play_time = models.PositiveSmallIntegerField('Время игры (мин)', default=60)
    age = models.CharField('Возраст', max_length=5, choices=AGE_CHOICES, default='10+')
    is_available = models.BooleanField('В продаже', default=True)
    is_featured = models.BooleanField('На главной', default=False)
    created_at = models.DateTimeField('Создан', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлён', auto_now=True)

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('store:product_detail', kwargs={'slug': self.slug})

    @property
    def discount_percent(self):
        if self.old_price and self.old_price > self.price:
            return int((1 - self.price / self.old_price) * 100)
        return 0

    @property
    def in_stock(self):
        return self.stock > 0


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE,
                                related_name='images', verbose_name='Товар')
    image = models.ImageField('Фото', upload_to='products/gallery/')

    class Meta:
        verbose_name = 'Фото товара'
        verbose_name_plural = 'Фото товара'


class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE,
                                related_name='reviews', verbose_name='Товар')
    user = models.ForeignKey(User, on_delete=models.CASCADE,
                             verbose_name='Пользователь')
    rating = models.PositiveSmallIntegerField('Оценка',
                                              choices=[(i, str(i)) for i in range(1, 6)])
    text = models.TextField('Отзыв')
    created_at = models.DateTimeField('Дата', auto_now_add=True)

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        unique_together = ['product', 'user']
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user} → {self.product} ({self.rating}★)'


class Order(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новый'),
        ('confirmed', 'Подтверждён'),
        ('paid', 'Оплачен'),
        ('shipped', 'Отправлен'),
        ('delivered', 'Доставлен'),
        ('cancelled', 'Отменён'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                             verbose_name='Пользователь')
    first_name = models.CharField('Имя', max_length=100)
    last_name = models.CharField('Фамилия', max_length=100)
    email = models.EmailField('Email')
    phone = models.CharField('Телефон', max_length=20)
    address = models.TextField('Адрес доставки')
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='new')
    comment = models.TextField('Комментарий', blank=True)
    total_price = models.DecimalField('Итого', max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField('Создан', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлён', auto_now=True)

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']

    def __str__(self):
        return f'Заказ #{self.pk} — {self.first_name} {self.last_name}'

    def get_absolute_url(self):
        return reverse('store:order_detail', kwargs={'pk': self.pk})


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE,
                              related_name='items', verbose_name='Заказ')
    product = models.ForeignKey(Product, on_delete=models.PROTECT,
                                verbose_name='Товар')
    price = models.DecimalField('Цена на момент заказа', max_digits=10, decimal_places=2, default=0)
    quantity = models.PositiveSmallIntegerField('Количество', default=1)

    class Meta:
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказа'

    def __str__(self):
        return f'{self.product} × {self.quantity}'

    @property
    def subtotal(self):
        if self.price is None:
            return 0
        return self.price * self.quantity
