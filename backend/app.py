from flask import Flask
from flask_cors import CORS
from config import Config
from datetime import datetime
from extensions import mongo, jwt  # Импорт из extensions.py


def create_app():
    """Фабрика приложения"""
    # Инициализация Flask приложения
    app = Flask(__name__)
    app.config.from_object(Config)

    # Инициализация расширений с приложением
    mongo.init_app(app)
    jwt.init_app(app)
    CORS(app, origins="*")

    # Импорт маршрутов ПОСЛЕ инициализации расширений
    from routes.auth import auth_bp
    from routes.books import books_bp
    from routes.cart import cart_bp
    from routes.orders import orders_bp

    # Регистрация blueprints
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(books_bp, url_prefix='/api/books')
    app.register_blueprint(cart_bp, url_prefix='/api/cart')
    app.register_blueprint(orders_bp, url_prefix='/api/orders')

    # Создание индексов при запуске
    with app.app_context():
        # Индекс для уникального email пользователя
        mongo.db.users.create_index('email', unique=True)
        # Индекс для книг
        mongo.db.books.create_index('title')
        mongo.db.books.create_index('author')

    @app.route('/')
    def index():
        return {'message': 'Bookstore API is running', 'timestamp': datetime.now().isoformat()}

    return app


# Создание приложения
app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5000)