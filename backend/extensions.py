from flask_pymongo import PyMongo
from flask_jwt_extended import JWTManager

# Создание экземпляров расширений без инициализации
mongo = PyMongo()
jwt = JWTManager()