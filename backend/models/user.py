from datetime import datetime
import bcrypt


class User:
    """Модель пользователя"""

    @staticmethod
    def create_user(username, email, password):
        """Создание структуры пользователя для MongoDB"""
        # Хеширование пароля
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        return {
            'username': username,  # Имя пользователя
            'email': email.lower(),  # Email в нижнем регистре
            'password': hashed_password,
            'cart': [],  # Корзина пользователя
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }

    @staticmethod
    def verify_password(hashed_password, plain_password):
        """Проверка пароля"""
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password)

    @staticmethod
    def serialize(user):
        """Сериализация пользователя (без пароля)"""
        return {
            '_id': str(user['_id']),
            'username': user.get('username', ''),
            'email': user.get('email', ''),
            'cart': user.get('cart', []),
            'created_at': user.get('created_at', '').isoformat() if user.get('created_at') else ''
        }