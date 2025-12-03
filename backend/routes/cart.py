from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from extensions import mongo  # Изменено!
from bson import ObjectId
from utils.auth_middleware import auth_required

cart_bp = Blueprint('cart', __name__)


@cart_bp.route('', methods=['GET'])
@auth_required
def get_cart():
    """Получение корзины пользователя"""
    try:
        user_id = get_jwt_identity()
        user = mongo.db.users.find_one({'_id': ObjectId(user_id)})

        if not user:
            return jsonify({'error': 'Пользователь не найден'}), 404

        # Получение полной информации о книгах в корзине
        cart = user.get('cart', [])
        cart_items = []
        total_price = 0

        for item in cart:
            book = mongo.db.books.find_one({'_id': ObjectId(item['book_id'])})
            if book:
                cart_item = {
                    'book_id': str(book['_id']),
                    'title': book['title'],
                    'author': book['author'],
                    'price': book['price'],
                    'quantity': item['quantity'],
                    'subtotal': book['price'] * item['quantity']
                }
                cart_items.append(cart_item)
                total_price += cart_item['subtotal']

        return jsonify({
            'cart': cart_items,
            'total_price': total_price
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@cart_bp.route('/add', methods=['POST'])
@auth_required
def add_to_cart():
    """Добавление книги в корзину"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()

        book_id = data.get('book_id')
        quantity = data.get('quantity', 1)

        if not book_id:
            return jsonify({'error': 'ID книги обязателен'}), 400

        # Проверка существования книги
        book = mongo.db.books.find_one({'_id': ObjectId(book_id)})
        if not book:
            return jsonify({'error': 'Книга не найдена'}), 404

        # Проверка наличия
        if not book.get('in_stock', False):
            return jsonify({'error': 'Книга отсутствует в наличии'}), 400

        if book.get('quantity', 0) < quantity:
            return jsonify({'error': f'Недостаточно книг в наличии. Доступно: {book.get("quantity", 0)}'}), 400

        # Получение пользователя
        user = mongo.db.users.find_one({'_id': ObjectId(user_id)})
        cart = user.get('cart', [])

        # Проверка, есть ли уже эта книга в корзине
        book_in_cart = False
        for item in cart:
            if item['book_id'] == book_id:
                # Увеличиваем количество
                item['quantity'] += quantity
                book_in_cart = True
                break

        if not book_in_cart:
            # Добавляем новую книгу в корзину
            cart.append({
                'book_id': book_id,
                'quantity': quantity
            })

        # Обновление корзины пользователя
        mongo.db.users.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': {'cart': cart}}
        )

        return jsonify({
            'message': 'Книга добавлена в корзину',
            'cart_size': len(cart)
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@cart_bp.route('/update', methods=['PUT'])
@auth_required
def update_cart_item():
    """Обновление количества книги в корзине"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()

        book_id = data.get('book_id')
        quantity = data.get('quantity')

        if not book_id or quantity is None:
            return jsonify({'error': 'ID книги и количество обязательны'}), 400

        # Получение пользователя
        user = mongo.db.users.find_one({'_id': ObjectId(user_id)})
        cart = user.get('cart', [])

        # Обновление или удаление элемента
        updated_cart = []
        for item in cart:
            if item['book_id'] == book_id:
                if quantity > 0:
                    # Проверка наличия на складе
                    book = mongo.db.books.find_one({'_id': ObjectId(book_id)})
                    if book.get('quantity', 0) < quantity:
                        return jsonify(
                            {'error': f'Недостаточно книг в наличии. Доступно: {book.get("quantity", 0)}'}), 400
                    item['quantity'] = quantity
                    updated_cart.append(item)
                # Если quantity = 0, элемент не добавляется (удаляется)
            else:
                updated_cart.append(item)

        # Обновление корзины
        mongo.db.users.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': {'cart': updated_cart}}
        )

        return jsonify({'message': 'Корзина обновлена'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@cart_bp.route('/remove/<book_id>', methods=['DELETE'])
@auth_required
def remove_from_cart(book_id):
    """Удаление книги из корзины"""
    try:
        user_id = get_jwt_identity()

        # Получение пользователя
        user = mongo.db.users.find_one({'_id': ObjectId(user_id)})
        cart = user.get('cart', [])

        # Удаление книги из корзины
        updated_cart = [item for item in cart if item['book_id'] != book_id]

        # Обновление корзины
        mongo.db.users.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': {'cart': updated_cart}}
        )

        return jsonify({'message': 'Книга удалена из корзины'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@cart_bp.route('/clear', methods=['DELETE'])
@auth_required
def clear_cart():
    """Очистка всей корзины"""
    try:
        user_id = get_jwt_identity()

        # Очистка корзины
        mongo.db.users.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': {'cart': []}}
        )

        return jsonify({'message': 'Корзина очищена'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500