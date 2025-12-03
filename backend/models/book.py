from datetime import datetime
from bson import ObjectId


class Book:
    """Модель книги"""

    @staticmethod
    def create_book(title, author, description, written_date, price, in_stock=True, quantity=0):
        """Создание структуры книги для MongoDB"""
        return {
            'title': title,
            'author': author,  # ФИО автора
            'description': description,  # Описание книги
            'written_date': written_date,  # Дата написания
            'price': float(price),
            'in_stock': in_stock,  # В наличии или нет
            'quantity': int(quantity),  # Количество на складе
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }

    @staticmethod
    def serialize(book):
        """Сериализация книги для отправки в JSON"""
        return {
            '_id': str(book['_id']),
            'title': book.get('title', ''),
            'author': book.get('author', ''),
            'description': book.get('description', ''),
            'written_date': book.get('written_date', ''),
            'price': book.get('price', 0),
            'in_stock': book.get('in_stock', False),
            'quantity': book.get('quantity', 0),
            'created_at': book.get('created_at', '').isoformat() if book.get('created_at') else '',
            'updated_at': book.get('updated_at', '').isoformat() if book.get('updated_at') else ''
        }