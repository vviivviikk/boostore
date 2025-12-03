from datetime import datetime
from bson import ObjectId


class Order:
    """Модель заказа"""

    @staticmethod
    def create_order(user_id, username, email, books, total_price, address, delivery_time):
        """Создание структуры заказа для MongoDB"""
        return {
            'user_id': ObjectId(user_id),
            'username': username,  # Имя берется из учетной записи
            'email': email,  # Email берется из учетной записи
            'books': books,  # Список книг в заказе
            'total_price': float(total_price),
            'address': address,  # Адрес доставки
            'delivery_time': delivery_time,  # Желаемое время доставки
            'status': 'pending',  # Статус: pending, processing, delivered, cancelled
            'payment_method': 'cash_on_delivery',  # Оплата при получении
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }

    @staticmethod
    def serialize(order):
        """Сериализация заказа для отправки в JSON"""
        return {
            '_id': str(order['_id']),
            'user_id': str(order.get('user_id', '')),
            'username': order.get('username', ''),
            'email': order.get('email', ''),
            'books': order.get('books', []),
            'total_price': order.get('total_price', 0),
            'address': order.get('address', ''),
            'delivery_time': order.get('delivery_time', ''),
            'status': order.get('status', 'pending'),
            'payment_method': order.get('payment_method', 'cash_on_delivery'),
            'created_at': order.get('created_at', '').isoformat() if order.get('created_at') else '',
            'updated_at': order.get('updated_at', '').isoformat() if order.get('updated_at') else ''
        }