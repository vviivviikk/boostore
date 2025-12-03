from flask import Blueprint, request, jsonify
from extensions import mongo  # Изменено!
from models.book import Book
from bson import ObjectId
import math

books_bp = Blueprint('books', __name__)


@books_bp.route('', methods=['GET'])
def get_books():
    """Получение списка всех книг с пагинацией"""
    try:
        # Параметры пагинации
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 10))
        skip = (page - 1) * limit

        # Параметры фильтрации
        search = request.args.get('search', '')
        in_stock_only = request.args.get('in_stock', 'false').lower() == 'true'

        # Построение фильтра
        filter_query = {}
        if search:
            filter_query['$or'] = [
                {'title': {'$regex': search, '$options': 'i'}},
                {'author': {'$regex': search, '$options': 'i'}}
            ]
        if in_stock_only:
            filter_query['in_stock'] = True

        # Получение книг
        total = mongo.db.books.count_documents(filter_query)
        books = mongo.db.books.find(filter_query).skip(skip).limit(limit)

        # Сериализация результатов
        books_list = [Book.serialize(book) for book in books]

        return jsonify({
            'books': books_list,
            'pagination': {
                'page': page,
                'limit': limit,
                'total': total,
                'pages': math.ceil(total / limit)
            }
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@books_bp.route('/<book_id>', methods=['GET'])
def get_book(book_id):
    """Получение подробной информации о книге"""
    try:
        book = mongo.db.books.find_one({'_id': ObjectId(book_id)})

        if not book:
            return jsonify({'error': 'Книга не найдена'}), 404

        return jsonify({'book': Book.serialize(book)}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@books_bp.route('', methods=['POST'])
def create_book():
    """Создание новой книги (для администратора - добавьте проверку прав)"""
    try:
        data = request.get_json()

        # Валидация обязательных полей
        required_fields = ['title', 'author', 'written_date', 'price']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Поле {field} обязательно'}), 400

        # Создание книги
        new_book = Book.create_book(
            title=data['title'],
            author=data['author'],
            description=data.get('description', ''),
            written_date=data['written_date'],
            price=data['price'],
            in_stock=data.get('in_stock', True),
            quantity=data.get('quantity', 0)
        )

        result = mongo.db.books.insert_one(new_book)
        new_book['_id'] = result.inserted_id

        return jsonify({
            'message': 'Книга успешно добавлена',
            'book': Book.serialize(new_book)
        }), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@books_bp.route('/seed', methods=['POST'])
def seed_books():
    """Заполнение базы данных тестовыми книгами"""
    try:
        # Проверка, есть ли уже книги
        if mongo.db.books.count_documents({}) > 0:
            return jsonify({'message': 'База данных уже содержит книги'}), 200

        # Тестовые данные - русская классика
        test_books = [
            # Пушкин
            {
                'title': 'Евгений Онегин',
                'author': 'Александр Сергеевич Пушкин',
                'description': 'Роман в стихах, энциклопедия русской жизни',
                'written_date': '1833',
                'price': 450,
                'in_stock': True,
                'quantity': 15
            },
            {
                'title': 'Капитанская дочка',
                'author': 'Александр Сергеевич Пушкин',
                'description': 'Исторический роман о Пугачевском восстании',
                'written_date': '1836',
                'price': 380,
                'in_stock': True,
                'quantity': 12
            },
            {
                'title': 'Дубровский',
                'author': 'Александр Сергеевич Пушкин',
                'description': 'Роман о благородном разбойнике',
                'written_date': '1833',
                'price': 350,
                'in_stock': True,
                'quantity': 10
            },

            # Достоевский
            {
                'title': 'Преступление и наказание',
                'author': 'Федор Михайлович Достоевский',
                'description': 'Социально-психологический и философский роман',
                'written_date': '1866',
                'price': 650,
                'in_stock': True,
                'quantity': 20
            },
            {
                'title': 'Идиот',
                'author': 'Федор Михайлович Достоевский',
                'description': 'Роман о "положительно прекрасном человеке"',
                'written_date': '1869',
                'price': 680,
                'in_stock': True,
                'quantity': 15
            },
            {
                'title': 'Братья Карамазовы',
                'author': 'Федор Михайлович Достоевский',
                'description': 'Философский роман о вере, сомнении и нравственности',
                'written_date': '1880',
                'price': 750,
                'in_stock': True,
                'quantity': 18
            },
            {
                'title': 'Бесы',
                'author': 'Федор Михайлович Достоевский',
                'description': 'Роман о нигилизме и революционном движении',
                'written_date': '1872',
                'price': 620,
                'in_stock': False,
                'quantity': 0
            },

            # Толстой
            {
                'title': 'Война и мир',
                'author': 'Лев Николаевич Толстой',
                'description': 'Роман-эпопея о русском обществе в эпоху войн против Наполеона',
                'written_date': '1869',
                'price': 850,
                'in_stock': True,
                'quantity': 25
            },
            {
                'title': 'Анна Каренина',
                'author': 'Лев Николаевич Толстой',
                'description': 'Роман о трагической любви замужней женщины',
                'written_date': '1877',
                'price': 720,
                'in_stock': True,
                'quantity': 22
            },
            {
                'title': 'Воскресение',
                'author': 'Лев Николаевич Толстой',
                'description': 'Роман о духовном перерождении человека',
                'written_date': '1899',
                'price': 580,
                'in_stock': True,
                'quantity': 10
            },
            {
                'title': 'Смерть Ивана Ильича',
                'author': 'Лев Николаевич Толстой',
                'description': 'Повесть о смысле жизни и неизбежности смерти',
                'written_date': '1886',
                'price': 420,
                'in_stock': True,
                'quantity': 14
            },

            # Булгаков
            {
                'title': 'Мастер и Маргарита',
                'author': 'Михаил Афанасьевич Булгаков',
                'description': 'Роман о дьяволе, посетившем Советскую Москву',
                'written_date': '1940',
                'price': 700,
                'in_stock': True,
                'quantity': 30
            },
            {
                'title': 'Собачье сердце',
                'author': 'Михаил Афанасьевич Булгаков',
                'description': 'Сатирическая повесть о превращении собаки в человека',
                'written_date': '1925',
                'price': 450,
                'in_stock': True,
                'quantity': 18
            },
            {
                'title': 'Белая гвардия',
                'author': 'Михаил Афанасьевич Булгаков',
                'description': 'Роман о судьбе русской интеллигенции во время Гражданской войны',
                'written_date': '1924',
                'price': 550,
                'in_stock': True,
                'quantity': 12
            },

            # Гоголь
            {
                'title': 'Мертвые души',
                'author': 'Николай Васильевич Гоголь',
                'description': 'Поэма о похождениях Чичикова',
                'written_date': '1842',
                'price': 520,
                'in_stock': True,
                'quantity': 16
            },
            {
                'title': 'Ревизор',
                'author': 'Николай Васильевич Гоголь',
                'description': 'Комедия о чиновничьей России',
                'written_date': '1836',
                'price': 380,
                'in_stock': True,
                'quantity': 14
            },

            # Чехов
            {
                'title': 'Вишневый сад',
                'author': 'Антон Павлович Чехов',
                'description': 'Пьеса о конце дворянской эпохи',
                'written_date': '1904',
                'price': 420,
                'in_stock': True,
                'quantity': 11
            },
            {
                'title': 'Дама с собачкой',
                'author': 'Антон Павлович Чехов',
                'description': 'Рассказ о запретной любви',
                'written_date': '1899',
                'price': 350,
                'in_stock': True,
                'quantity': 13
            },

            # Тургенев
            {
                'title': 'Отцы и дети',
                'author': 'Иван Сергеевич Тургенев',
                'description': 'Роман о конфликте поколений',
                'written_date': '1862',
                'price': 480,
                'in_stock': True,
                'quantity': 15
            },
            {
                'title': 'Муму',
                'author': 'Иван Сергеевич Тургенев',
                'description': 'Рассказ о глухонемом дворнике Герасиме',
                'written_date': '1854',
                'price': 320,
                'in_stock': True,
                'quantity': 20
            },

            # Лермонтов
            {
                'title': 'Герой нашего времени',
                'author': 'Михаил Юрьевич Лермонтов',
                'description': 'Психологический роман о "лишнем человеке"',
                'written_date': '1840',
                'price': 450,
                'in_stock': True,
                'quantity': 17
            }
        ]

        # Добавление книг в базу данных
        books_to_insert = []
        for book_data in test_books:
            books_to_insert.append(Book.create_book(**book_data))

        mongo.db.books.insert_many(books_to_insert)

        return jsonify({'message': f'Добавлено {len(test_books)} тестовых книг'}), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500