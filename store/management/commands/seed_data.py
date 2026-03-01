"""
python manage.py seed_data
Заполняет базу тестовыми данными: категории, товары, суперпользователь.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from store.models import Category, Product, ProductImage
from decimal import Decimal
from PIL import Image, ImageDraw
import io


CATEGORIES = [
    ('Стратегии', 'strategii', 'Стратегические настольные игры для вдумчивых игроков'),
    ('Семейные', 'semeynye', 'Игры для всей семьи, подходящие детям и взрослым'),
    ('Карточные', 'kartochnye', 'Карточные игры на любой вкус'),
    ('Кооперативные', 'kooperativnye', 'Играйте вместе против игры'),
    ('Детские', 'detskie', 'Игры для самых маленьких'),
    ('Вечеринки', 'vecherinki', 'Весёлые игры для больших компаний'),
]

PRODUCTS = [
    # (name, slug, category_slug, price, old_price, players_min, players_max, time, age, stock, featured, desc)
    ('Колонизаторы', 'kolonizatory', 'strategii', 2990, 3490, 3, 4, 120, '10+', 15, True,
     'Классическая стратегия о строительстве поселений. Торгуй ресурсами, строй дороги и стань самым влиятельным колонистом острова Катан.'),
    ('Каркассон', 'karkascon', 'strategii', 1890, None, 2, 5, 45, '8+', 8, True,
     'Тайловая стратегия о строительстве средневекового пейзажа. Размещайте тайлы и выставляйте рыцарей, монахов и крестьян.'),
    ('Пандемия', 'pandemiya', 'kooперativnye', 2490, 2990, 2, 4, 60, '8+', 12, True,
     'Кооперативная игра: вы и ваша команда — учёные, спасающие мир от четырёх смертельных эпидемий.'),
    ('Имаджинариум', 'imaginarum', 'semeynye', 1590, None, 4, 7, 40, '8+', 20, True,
     'Игра на ассоциации с красивыми иллюстрациями. Угадайте, какую карту имел в виду рассказчик по его ключевому слову.'),
    ('Уно', 'uno', 'kartochnye', 490, 590, 2, 10, 30, '6+', 50, False,
     'Легендарная карточная игра. Избавьтесь от карт первым, применяя специальные действия против соперников.'),
    ('Мафия', 'mafiya', 'vecherinki', 790, None, 6, 16, 60, '14+', 25, False,
     'Классическая психологическая ролевая игра. Мирные жители против мафии — кто кого перехитрит?'),
    ('Азул', 'azul', 'strategii', 2190, 2590, 2, 4, 45, '8+', 7, True,
     'Элегантная абстрактная игра о декорировании дворца португальского короля Мануэля I.'),
    ('Котики-Взрывники', 'exploding-kittens', 'kartochnye', 1290, 1490, 2, 5, 20, '8+', 18, False,
     'Весёлая карточная игра-рулетка. Не тяни взрывного котёнка — или используй карты, чтобы избежать этого!'),
    ('Тикет ту Райд', 'ticket-to-ride', 'semeynye', 3490, None, 2, 5, 75, '8+', 5, True,
     'Постройте самую длинную железную дорогу через всю страну. Соединяй города и выполняй маршрутные карты.'),
    ('Диксит', 'dixit', 'semeynye', 2190, 2490, 3, 6, 30, '6+', 11, True,
     'Игра на воображение с потрясающими иллюстрациями. Придумайте ассоциацию и поймайте соперников на блефе.'),
    ('Splendor', 'splendor', 'strategii', 2290, None, 2, 4, 30, '10+', 9, False,
     'Игра о торговле драгоценными камнями эпохи Возрождения. Собирайте ресурсы, покупайте шахты и привлекайте аристократов.'),
    ('Гарказур', 'guarashi', 'detskie', 890, 990, 2, 4, 25, '3+', 30, False,
     'Простая и весёлая игра для самых маленьких. Тренирует память, внимание и мелкую моторику.'),
    ('Элдрич Хоррор', 'eldrich-horror', 'kooперativnye', 4490, 4990, 1, 8, 180, '14+', 4, False,
     'Эпическая кооперативная игра в сеттинге Лавкрафта. Расследуйте дела, путешествуйте по миру и предотвратите пробуждение Древних.'),
    ('Свинтус', 'svintus', 'vecherinki', 690, None, 2, 10, 20, '6+', 35, False,
     'Скоростная карточная игра. Будьте первым, кто избавится от всех карт, отбивая карты соперников!'),
    ('Клуэдо', 'kluedo', 'semeynye', 1990, None, 3, 6, 60, '10+', 6, False,
     'Классическая детективная настольная игра. Найдите убийцу, орудие и место преступления раньше других.'),
]


class Command(BaseCommand):
    help = 'Заполняет базу тестовыми данными'

    def generate_placeholder_image(self, name):
        """Генерирует простое placeholder изображение"""
        img = Image.new('RGB', (400, 400), color=(200, 240, 200))
        draw = ImageDraw.Draw(img)
        # Рисуем кубик 🎲 для игр
        draw.rectangle([150, 150, 250, 250], fill=(200, 150, 200), outline=(100, 50, 100), width=3)
        # Сохраняем в буфер
        img_io = io.BytesIO()
        img.save(img_io, format='PNG')
        img_io.seek(0)
        return ContentFile(img_io.getvalue(), name=f'{name}.png')

    def handle(self, *args, **options):
        self.stdout.write('Создаём категории...')
        categories = {}
        for name, slug, desc in CATEGORIES:
            cat, created = Category.objects.get_or_create(
                slug=slug,
                defaults={'name': name, 'description': desc}
            )
            categories[slug] = cat
            if created:
                self.stdout.write(f'  ✅ {name}')

        self.stdout.write('Создаём товары...')
        for row in PRODUCTS:
            (name, slug, cat_slug, price, old_price,
             pmin, pmax, time, age, stock, featured, desc) = row

            # попытаемся найти категорию
            cat = categories.get(cat_slug) or categories.get('strategii')

            product, created = Product.objects.get_or_create(
                slug=slug,
                defaults={
                    'name': name,
                    'category': cat,
                    'price': Decimal(price),
                    'old_price': Decimal(old_price) if old_price else None,
                    'players_min': pmin,
                    'players_max': pmax,
                    'play_time': time,
                    'age': age,
                    'stock': stock,
                    'is_featured': featured,
                    'is_available': True,
                    'description': desc,
                }
            )
            if created:
                self.stdout.write(f'  ✅ {name}')
            
            # Добавляем gallery image если её еще нет
            if not product.images.exists():
                img_file = self.generate_placeholder_image(slug)
                ProductImage.objects.create(product=product, image=img_file)

        self.stdout.write('Создаём суперпользователя...')
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            self.stdout.write('  ✅ admin / admin123')
        else:
            self.stdout.write('  ℹ️  admin уже существует')

        self.stdout.write(self.style.SUCCESS('\n✅ Готово! База заполнена.'))
        self.stdout.write('  Запустите: python manage.py runserver')
        self.stdout.write('  Магазин: http://127.0.0.1:8000/')
        self.stdout.write('  Админ-панель: http://127.0.0.1:8000/admin/')
        self.stdout.write('  Логин: admin / admin123')
