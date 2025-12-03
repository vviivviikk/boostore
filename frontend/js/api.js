// API сервис для работы с бэкендом
class ApiService {
    constructor() {
        // Базовый URL бэкенда
        this.baseURL = 'http://localhost:5000/api';

        // Получаем токен из localStorage при инициализации
        this.token = localStorage.getItem('token');
    }

    // Установка токена авторизации
    setToken(token) {
        this.token = token;
        localStorage.setItem('token', token);
    }

    // Удаление токена
    removeToken() {
        this.token = null;
        localStorage.removeItem('token');
    }

    // Базовый метод для выполнения запросов
    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;

        // Добавляем заголовки
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };

        // Добавляем токен авторизации если он есть
        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }

        try {
            const response = await fetch(url, {
                ...options,
                headers
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Ошибка запроса');
            }

            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }

    // ========== АВТОРИЗАЦИЯ ==========

    // Регистрация
    async register(username, email, password) {
        const data = await this.request('/auth/register', {
            method: 'POST',
            body: JSON.stringify({ username, email, password })
        });

        if (data.access_token) {
            this.setToken(data.access_token);
        }

        return data;
    }

    // Вход
    async login(email, password) {
        const data = await this.request('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ email, password })
        });

        if (data.access_token) {
            this.setToken(data.access_token);
        }

        return data;
    }

    // Получение текущего пользователя
    async getCurrentUser() {
        return await this.request('/auth/me', {
            method: 'GET'
        });
    }

    // ========== КНИГИ ==========

    // Получение списка книг
    async getBooks(page = 1, limit = 12, search = '', inStockOnly = false) {
        const params = new URLSearchParams({
            page: page,
            limit: limit,
            search: search,
            in_stock: inStockOnly
        });

        return await this.request(`/books?${params}`, {
            method: 'GET'
        });
    }

    // Получение одной книги
    async getBook(bookId) {
        return await this.request(`/books/${bookId}`, {
            method: 'GET'
        });
    }

    // Заполнение тестовыми данными
    async seedBooks() {
        return await this.request('/books/seed', {
            method: 'POST'
        });
    }

    // ========== КОРЗИНА ==========

    // Получение корзины
    async getCart() {
        return await this.request('/cart', {
            method: 'GET'
        });
    }

    // Добавление в корзину
    async addToCart(bookId, quantity = 1) {
        return await this.request('/cart/add', {
            method: 'POST',
            body: JSON.stringify({ book_id: bookId, quantity: quantity })
        });
    }

    // Обновление количества в корзине
    async updateCartItem(bookId, quantity) {
        return await this.request('/cart/update', {
            method: 'PUT',
            body: JSON.stringify({ book_id: bookId, quantity: quantity })
        });
    }

    // Удаление из корзины
    async removeFromCart(bookId) {
        return await this.request(`/cart/remove/${bookId}`, {
            method: 'DELETE'
        });
    }

    // Очистка корзины
    async clearCart() {
        return await this.request('/cart/clear', {
            method: 'DELETE'
        });
    }

    // ========== ЗАКАЗЫ ==========

    // Создание заказа
    async createOrder(address, deliveryTime) {
        return await this.request('/orders', {
            method: 'POST',
            body: JSON.stringify({
                address: address,
                delivery_time: deliveryTime
            })
        });
    }

    // Получение заказов пользователя
    async getUserOrders(page = 1, limit = 10) {
        const params = new URLSearchParams({
            page: page,
            limit: limit
        });

        return await this.request(`/orders?${params}`, {
            method: 'GET'
        });
    }

    // Получение одного заказа
    async getOrder(orderId) {
        return await this.request(`/orders/${orderId}`, {
            method: 'GET'
        });
    }

    // Отмена заказа
    async cancelOrder(orderId) {
        return await this.request(`/orders/${orderId}/cancel`, {
            method: 'PUT'
        });
    }
}

// Создаем экземпляр API сервиса
const api = new ApiService();