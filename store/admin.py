from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Product, ProductImage, Review, Order, OrderItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'product_count')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)

    def product_count(self, obj):
        return obj.products.count()
    product_count.short_description = 'Товаров'


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 2


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'stock', 'is_available',
                    'is_featured', 'preview')
    list_filter = ('category', 'is_available', 'is_featured', 'age')
    list_editable = ('price', 'stock', 'is_available', 'is_featured')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name', 'description')
    inlines = [ProductImageInline]
    fieldsets = (
        ('Основное', {
            'fields': ('category', 'name', 'slug', 'description', 'image')
        }),
        ('Цена и склад', {
            'fields': ('price', 'old_price', 'stock')
        }),
        ('Характеристики', {
            'fields': ('players_min', 'players_max', 'play_time', 'age')
        }),
        ('Публикация', {
            'fields': ('is_available', 'is_featured')
        }),
    )

    def preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" height="40" />', obj.image.url)
        return '—'
    preview.short_description = 'Фото'


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'created_at')
    list_filter = ('rating',)
    search_fields = ('product__name', 'user__username')
    readonly_fields = ('created_at',)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'price', 'quantity', 'subtotal_display')

    def subtotal_display(self, obj):
        return f'{obj.subtotal} ₽'
    subtotal_display.short_description = 'Сумма'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'first_name', 'last_name', 'email', 'status',
                    'total_price', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('first_name', 'last_name', 'email', 'phone')
    readonly_fields = ('created_at', 'updated_at', 'total_price')
    list_editable = ('status',)
    inlines = [OrderItemInline]
    fieldsets = (
        ('Покупатель', {
            'fields': ('user', 'first_name', 'last_name', 'email', 'phone')
        }),
        ('Доставка', {
            'fields': ('address', 'comment')
        }),
        ('Статус', {
            'fields': ('status', 'total_price', 'created_at', 'updated_at')
        }),
    )
