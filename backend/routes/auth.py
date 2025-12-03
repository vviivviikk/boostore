from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, get_jwt_identity
from extensions import mongo  # Изменено!
from models.user import User
from bson import ObjectId
from utils.auth_middleware import auth_required

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    """Регистрация нового пользователя"""
    try:
        data = request.get_json()

        # Валидация данных
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')

        if not username or not email or not password:
            return jsonify({'error': 'Все поля обязательны'}), 400

        # Проверка существующего пользователя
        existing_user = mongo.db.users.find_one({'email': email.lower()})
        if existing_user:
            return jsonify({'error': 'Пользователь с таким email уже существует'}), 409

        # Создание нового пользователя
        new_user = User.create_user(username, email, password)
        result = mongo.db.users.insert_one(new_user)

        # Создание JWT токена
        access_token = create_access_token(identity=str(result.inserted_id))

        return jsonify({
            'message': 'Регистрация успешна',
            'access_token': access_token,
            'user': {
                '_id': str(result.inserted_id),
                'username': username,
                'email': email
            }
        }), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """Авторизация пользователя"""
    try:
        data = request.get_json()

        email = data.get('email')
        password = data.get('password')

        if not email or not password:
            return jsonify({'error': 'Email и пароль обязательны'}), 400

        # Поиск пользователя
        user = mongo.db.users.find_one({'email': email.lower()})

        if not user or not User.verify_password(user['password'], password):
            return jsonify({'error': 'Неверный email или пароль'}), 401

        # Создание JWT токена
        access_token = create_access_token(identity=str(user['_id']))

        return jsonify({
            'message': 'Вход выполнен успешно',
            'access_token': access_token,
            'user': User.serialize(user)
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/me', methods=['GET'])
@auth_required
def get_current_user():
    """Получение информации о текущем пользователе"""
    try:
        user_id = get_jwt_identity()
        user = mongo.db.users.find_one({'_id': ObjectId(user_id)})

        if not user:
            return jsonify({'error': 'Пользователь не найден'}), 404

        return jsonify({'user': User.serialize(user)}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500