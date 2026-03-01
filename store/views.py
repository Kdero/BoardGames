from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.db.models import Q, Avg
from django.core.paginator import Paginator
from .models import Category, Product, Review, Order, OrderItem
from .forms import ReviewForm, OrderForm, SearchForm


# ─── Главная ────────────────────────────────────────────────────────────────

def index(request):
    featured = Product.objects.filter(is_featured=True, is_available=True)[:8]
    categories = Category.objects.all()
    new_arrivals = Product.objects.filter(is_available=True)[:6]
    return render(request, 'store/index.html', {
        'featured': featured,
        'categories': categories,
        'new_arrivals': new_arrivals,
    })


# ─── Каталог ────────────────────────────────────────────────────────────────

def catalog(request):
    products = Product.objects.filter(is_available=True)
    categories = Category.objects.all()
    form = SearchForm(request.GET)

    # фильтры
    category_slug = request.GET.get('category')
    query = request.GET.get('q', '').strip()
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    players = request.GET.get('players')
    age = request.GET.get('age')
    sort = request.GET.get('sort', '-created_at')

    active_category = None
    if category_slug:
        active_category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=active_category)

    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
    if min_price:
        try:
            products = products.filter(price__gte=float(min_price))
        except ValueError:
            pass
    if max_price:
        try:
            products = products.filter(price__lte=float(max_price))
        except ValueError:
            pass
    if players:
        try:
            p = int(players)
            products = products.filter(players_min__lte=p, players_max__gte=p)
        except ValueError:
            pass
    if age:
        products = products.filter(age=age)

    sort_map = {
        'price_asc': 'price', 'price_desc': '-price',
        'name': 'name', '-created_at': '-created_at',
    }
    products = products.order_by(sort_map.get(sort, '-created_at'))

    paginator = Paginator(products, 12)
    page = paginator.get_page(request.GET.get('page'))

    return render(request, 'store/catalog.html', {
        'page': page,
        'categories': categories,
        'active_category': active_category,
        'query': query,
        'sort': sort,
        'form': form,
        'age_choices': Product.AGE_CHOICES,
        'min_price': min_price or '',
        'max_price': max_price or '',
        'players': players or '',
        'age': age or '',
    })


def category_view(request, slug):
    return redirect(f'/catalog/?category={slug}')


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_available=True)
    reviews = product.reviews.select_related('user').all()
    avg_rating = reviews.aggregate(avg=Avg('rating'))['avg']
    user_review = None

    if request.user.is_authenticated:
        try:
            user_review = Review.objects.get(product=product, user=request.user)
        except Review.DoesNotExist:
            pass

    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.warning(request, 'Войдите, чтобы оставить отзыв.')
            return redirect('store:product_detail', slug=slug)
        if user_review:
            messages.info(request, 'Вы уже оставляли отзыв на этот товар.')
        else:
            form = ReviewForm(request.POST)
            if form.is_valid():
                r = form.save(commit=False)
                r.product = product
                r.user = request.user
                r.save()
                messages.success(request, 'Спасибо за отзыв!')
                return redirect('store:product_detail', slug=slug)
    else:
        form = ReviewForm()

    related = Product.objects.filter(
        category=product.category, is_available=True
    ).exclude(pk=product.pk)[:4]

    return render(request, 'store/product_detail.html', {
        'product': product,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'user_review': user_review,
        'form': form,
        'related': related,
    })


# ─── Корзина ────────────────────────────────────────────────────────────────

def _get_cart(request):
    return request.session.get('cart', {})


def _save_cart(request, cart):
    request.session['cart'] = cart
    request.session.modified = True


def cart(request):
    cart_data = _get_cart(request)
    items = []
    total = 0
    for product_id, qty in cart_data.items():
        try:
            p = Product.objects.get(pk=int(product_id), is_available=True)
            subtotal = p.price * qty
            total += subtotal
            items.append({'product': p, 'qty': qty, 'subtotal': subtotal})
        except Product.DoesNotExist:
            pass
    return render(request, 'store/cart.html', {'items': items, 'total': total})


def cart_add(request, pk):
    product = get_object_or_404(Product, pk=pk, is_available=True)
    cart_data = _get_cart(request)
    key = str(pk)
    qty = int(request.POST.get('qty', 1))
    if key in cart_data:
        cart_data[key] = min(cart_data[key] + qty, product.stock)
    else:
        cart_data[key] = min(qty, product.stock)
    _save_cart(request, cart_data)
    messages.success(request, f'«{product.name}» добавлен в корзину.')
    return redirect(request.META.get('HTTP_REFERER', 'store:catalog'))


def cart_remove(request, pk):
    cart_data = _get_cart(request)
    cart_data.pop(str(pk), None)
    _save_cart(request, cart_data)
    return redirect('store:cart')


def cart_update(request, pk):
    cart_data = _get_cart(request)
    qty = int(request.POST.get('qty', 1))
    if qty > 0:
        cart_data[str(pk)] = qty
    else:
        cart_data.pop(str(pk), None)
    _save_cart(request, cart_data)
    return redirect('store:cart')


# ─── Оформление заказа ──────────────────────────────────────────────────────

def checkout(request):
    cart_data = _get_cart(request)
    if not cart_data:
        messages.warning(request, 'Ваша корзина пуста.')
        return redirect('store:cart')

    items = []
    total = 0
    for product_id, qty in cart_data.items():
        try:
            p = Product.objects.get(pk=int(product_id), is_available=True)
            subtotal = p.price * qty
            total += subtotal
            items.append({'product': p, 'qty': qty, 'subtotal': subtotal, 'price': p.price})
        except Product.DoesNotExist:
            pass

    initial = {}
    if request.user.is_authenticated:
        initial = {
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
        }

    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            if request.user.is_authenticated:
                order.user = request.user
            order.total_price = total
            order.save()
            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    price=item['price'],
                    quantity=item['qty'],
                )
            _save_cart(request, {})
            return redirect('store:order_success', pk=order.pk)
    else:
        form = OrderForm(initial=initial)

    return render(request, 'store/checkout.html', {
        'form': form, 'items': items, 'total': total,
    })


def order_success(request, pk):
    order = get_object_or_404(Order, pk=pk)
    return render(request, 'store/order_success.html', {'order': order})


def payment_stub(request, pk):
    """Заглушка платёжной системы — будет реализована позднее."""
    order = get_object_or_404(Order, pk=pk)
    return render(request, 'store/payment_stub.html', {'order': order})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'store/order_detail.html', {'order': order})


@login_required
def profile(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'store/profile.html', {'orders': orders})


# ─── Авторизация ────────────────────────────────────────────────────────────

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('store:index')
    else:
        form = UserCreationForm()
    return render(request, 'store/register.html', {'form': form})


# ─── Статические страницы ───────────────────────────────────────────────────

def about(request):
    return render(request, 'store/about.html')


def contacts(request):
    return render(request, 'store/contacts.html')
