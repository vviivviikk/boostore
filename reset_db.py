"""
Скрипт для очистки базы данных
"""

from pymongo import MongoClient
from dotenv import load_dotenv
import os

# Загрузка переменных окружения
load_dotenv()


def reset_database():
    """Полная очистка базы данных"""
    try:
        # Подключение к MongoDB
        mongo_uri = os.getenv('MONGO_URI', 'mongodb://localhost:27017/bookstore')
        client = MongoClient(mongo_uri)

        # Получение базы данных
        db_name = mongo_uri.split('/')[-1]
        db = client[db_name]

        print(f"Подключение к базе данных: {db_name}")

        # Получение списка всех коллекций
        collections = db.list_collection_names()

        if not collections:
            print("База данных уже пуста")
            return

        print(f"\nНайдено коллекций: {len(collections)}")

        # Удаление каждой коллекции
        for collection in collections:
            count = db[collection].count_documents({})
            db[collection].drop()
            print(f"✓ Удалена коллекция '{collection}' ({count} документов)")

        print(f"\n✅ База данных '{db_name}' полностью очищена!")
        print("\nТеперь вы можете запустить приложение и выполнить:")
        print("POST http://localhost:5000/api/books/seed")
        print("для добавления новых книг")

        client.close()

    except Exception as e:
        print(f"❌ Ошибка при очистке базы данных: {e}")


if __name__ == '__main__':
    print("=" * 60)
    print("ВНИМАНИЕ! Это действие удалит ВСЕ данные из базы данных!")
    print("=" * 60)

    response = input("\nВы уверены? Введите 'yes' для подтверждения: ")

    if response.lower() == 'yes':
        reset_database()
    else:
        print("Операция отменена")