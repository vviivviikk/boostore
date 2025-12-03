from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from extensions import mongo  # Изменено!
from models.order import Order
from bson import ObjectId
from datetime import datetime
from utils.auth_middleware import auth_required

orders_bp = Blueprint('orders', __name__)


@orders_bp.route('', methods=['POST'])
@auth_required
def create_order():
    """Создание нового заказа"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()

        # Получение данных для заказа
        address = data.get('address')
        delivery_time = data.get('delivery_time')

        if not address or not delivery_time:
            return jsonify({'error': 'Адрес и время доставки обязательны'}), 400

        # Получение пользователя и его корзины
        user = mongo.db.users.find_one({'_id': ObjectId(user_id)})
        if not user:
            return jsonify({'error': 'Пользователь не найден'}), 404

        cart = user.get('cart', [])
        if not cart:
            return jsonify({'error': 'Корзина пуста'}), 400

        # Подготовка списка книг и расчет общей стоимости
        order_books = []
        total_price = 0

        for item in cart:
            book = mongo.db.books.find_one({'_id': ObjectId(item['book_id'])})
            if not book:
                continue

            # Проверка наличия
            if not book.get('in_stock', False) or book.get('quantity', 0) < item['quantity']:
                return jsonify({
                    'error': f'Книга "{book["title"]}" недоступна в требуемом количестве'
                }), 400

            # Добавление книги в заказ
            order_books.append({
                'book_id': item['book_id'],
                'title': book['title'],
                'author': book['author'],
                'price': book['price'],
                'quantity': item['quantity'],
                'subtotal': book['price'] * item['quantity']
            })
            total_price += book['price'] * item['quantity']

            # Уменьшение количества на складе
            new_quantity = book['quantity'] - item['quantity']
            mongo.db.books.update_one(
                {'_id': ObjectId(item['book_id'])},
                {
                    '$set': {
                        'quantity': new_quantity,
                        'in_stock': new_quantity > 0
                    }
                }
            )

        if not order_books:
            return jsonify({'error': 'Не удалось создать заказ'}), 400

        # Создание заказа
        new_order = Order.create_order(
            user_id=user_id,
            username=user['username'],
            email=user['email'],
            books=order_books,
            total_price=total_price,
            address=address,
            delivery_time=delivery_time
        )

        # Сохранение заказа
        result = mongo.db.orders.insert_one(new_order)

        # Очистка корзины
        mongo.db.users.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': {'cart': []}}
        )

        new_order['_id'] = result.inserted_id

        return jsonify({
            'message': 'Вы успешно сделали свой заказ!',
            'order': Order.serialize(new_order)
        }), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@orders_bp.route('', methods=['GET'])
@auth_required
def get_user_orders():
    """Получение заказов пользователя"""
    try:
        user_id = get_jwt_identity()

        # Параметры пагинации
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 10))
        skip = (page - 1) * limit

        # Получение заказов
        orders = mongo.db.orders.find(
            {'user_id': ObjectId(user_id)}
        ).sort('created_at', -1).skip(skip).limit(limit)

        total = mongo.db.orders.count_documents({'user_id': ObjectId(user_id)})

        orders_list = [Order.serialize(order) for order in orders]

        return jsonify({
            'orders': orders_list,
            'pagination': {
                'page': page,
                'limit': limit,
                'total': total,
                'pages': (total + limit - 1) // limit
            }
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@orders_bp.route('/<order_id>', methods=['GET'])
@auth_required
def get_order(order_id):
    """Получение информации о конкретном заказе"""
    try:
        user_id = get_jwt_identity()

        # Поиск заказа
        order = mongo.db.orders.find_one({
            '_id': ObjectId(order_id),
            'user_id': ObjectId(user_id)
        })

        if not order:
            return jsonify({'error': 'Заказ не найден'}), 404

        return jsonify({'order': Order.serialize(order)}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@orders_bp.route('/<order_id>/cancel', methods=['PUT'])
@auth_required
def cancel_order(order_id):
    """Отмена заказа"""
    try:
        user_id = get_jwt_identity()

        # Поиск заказа
        order = mongo.db.orders.find_one({
            '_id': ObjectId(order_id),
            'user_id': ObjectId(user_id)
        })

        if not order:
            return jsonify({'error': 'Заказ не найден'}), 404

        # Проверка статуса
        if order['status'] != 'pending':
            return jsonify({'error': 'Можно отменить только заказы со статусом "в ожидании"'}), 400

        # Возврат книг на склад
        for book_item in order['books']:
            mongo.db.books.update_one(
                {'_id': ObjectId(book_item['book_id'])},
                {
                    '$inc': {'quantity': book_item['quantity']},
                    '$set': {'in_stock': True}
                }
            )

        # Обновление статуса заказа
        mongo.db.orders.update_one(
            {'_id': ObjectId(order_id)},
            {
                '$set': {
                    'status': 'cancelled',
                    'updated_at': datetime.utcnow()
                }
            }
        )

        return jsonify({'message': 'Заказ отменен'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500