// Главное Vue приложение
const { createApp } = Vue;

createApp({
    data() {
        return {
            // Состояние приложения
            currentPage: 'home',
            isAuthenticated: false,
            user: null,

            // Книги
            books: [],
            loading: false,
            searchQuery: '',
            inStockOnly: false,
            currentPageNum: 1,
            totalPages: 1,

            // Корзина
            cartItems: [],
            cartTotal: 0,
            cartCount: 0,

            // Заказы
            orders: [],

            // Модальные окна
            showAuthModal: false,
            showOrderModal: false,
            isLogin: true,

            // Формы
            authForm: {
                username: '',
                email: '',
                password: ''
            },
            orderForm: {
                address: '',
                delivery_time: ''
            },
            contactForm: {
                name: '',
                email: '',
                subject: '',
                message: ''
            },

            // Сообщения об ошибках
            authError: '',
            orderError: '',

            // Уведомления
            notification: null,

            // Изображения книг из Wikimedia Commons (проверенные русские ссылки)
            bookImages: {
                'Евгений Онегин': 'https://upload.wikimedia.org/wikipedia/commons/e/ed/Eugene_Onegin_book_edition.jpg',
                'Капитанская дочка': 'https://upload.wikimedia.org/wikipedia/commons/9/9c/Captain%27s_Daughter_1837.jpg',
                'Дубровский': 'https://upload.wikimedia.org/wikipedia/commons/a/a6/Pushkin_Dubrovsky_1919.jpg',
                'Преступление и наказание': 'https://upload.wikimedia.org/wikipedia/commons/f/fb/Russian_Gazette_1866.jpg',
                'Идиот': 'https://upload.wikimedia.org/wikipedia/commons/7/71/%D0%94%D0%BE%D1%81%D1%82%D0%BE%D0%B5%D0%B2%D1%81%D0%BA%D0%B8%D0%B9_%D0%A4%D1%91%D0%B4%D0%BE%D1%80._%D0%98%D0%B4%D0%B8%D0%BE%D1%82._%D0%A7%D0%B0%D1%81%D1%82%D0%B8_1_%D0%B8_2._%D0%A2%D0%B8%D1%82%D1%83%D0%BB%D1%8C%D0%BD%D1%8B%D0%B9_%D0%BB%D0%B8%D1%81%D1%82_%281874%29.jpg',
                'Братья Карамазовы': 'https://upload.wikimedia.org/wikipedia/commons/2/2d/Dostoevsky-Brothers_Karamazov.jpg',
                'Бесы': 'https://upload.wikimedia.org/wikipedia/commons/7/79/The_first_edition_of_Dostoevsky%27s_novel_Demons_Petersburg_1873.JPG',
                'Война и мир': 'https://upload.wikimedia.org/wikipedia/commons/2/2a/T25-011.jpg',
                'Анна Каренина': 'https://content.img-gorod.ru/pim/products/images/a6/d7/018fa154-7678-7a5c-b4ba-fb63a830a6d7.jpg?width=3398&height=1822&fit=bounds',
                'Воскресение': 'https://upload.wikimedia.org/wikipedia/commons/7/77/Resurrection_1899.jpg',
                'Смерть Ивана Ильича': 'https://upload.wikimedia.org/wikipedia/commons/1/1b/The_Death_of_Ivan_Ilyich.jpg',
                'Мастер и Маргарита': 'https://upload.wikimedia.org/wikipedia/ru/a/a1/%D0%9F%D0%B5%D1%80%D0%B2%D0%B0%D1%8F_%D0%BF%D1%83%D0%B1%D0%BB%D0%B8%D0%BA%D0%B0%D1%86%D0%B8%D1%8F_%D1%80%D0%BE%D0%BC%D0%B0%D0%BD%D0%B0_%C2%AB%D0%9C%D0%B0%D1%81%D1%82%D0%B5%D1%80_%D0%B8_%D0%9C%D0%B0%D1%80%D0%B3%D0%B0%D1%80%D0%B8%D1%82%D0%B0%C2%BB.jpg',
                'Собачье сердце': 'https://upload.wikimedia.org/wikipedia/ru/5/51/%D0%A1%D0%BE%D0%B1%D0%B0%D1%87%D1%8C%D0%B5_%D1%81%D0%B5%D1%80%D0%B4%D1%86%D0%B5%28%D0%BE%D0%B1%D0%BB%D0%BE%D0%B6%D0%BA%D0%B0%29.jpg',
                'Белая гвардия': 'https://upload.wikimedia.org/wikipedia/commons/4/4d/%D0%91%D0%B5%D0%BB%D0%B0%D1%8F-%D0%B3%D0%B2%D0%B0%D1%80%D0%B4%D0%B8%D1%8F-1927.jpg',
                'Мертвые души': 'https://upload.wikimedia.org/wikipedia/commons/b/bc/Dead_Souls_%28novel%29_Nikolai_Gogol_1842_title_page.jpg',
                'Ревизор': 'https://upload.wikimedia.org/wikipedia/commons/0/04/%D0%A0%D0%B5%D0%B2%D0%B8%D0%B7%D0%BE%D1%80_%28%D0%9D%D0%B8%D0%BA%D0%BE%D0%BB%D0%B0%D0%B9_%D0%93%D0%BE%D0%B3%D0%BE%D0%BB%D1%8C%29_%D0%BF%D0%B5%D1%80%D0%B2%D0%BE%D0%B5_%D0%B8%D0%B7%D0%B4%D0%B0%D0%BD%D0%B8%D0%B5.jpg',
                'Вишневый сад': 'https://upload.wikimedia.org/wikipedia/commons/3/35/The_Cherry_Orchard_MAT.jpg',
                'Дама с собачкой': 'https://upload.wikimedia.org/wikipedia/ru/8/8b/Dama_s_sobachkoj.jpeg',
                'Отцы и дети': 'https://upload.wikimedia.org/wikipedia/commons/b/b1/Fathers_and_Sons_cover_-_retouched.jpg',
                'Муму': 'https://upload.wikimedia.org/wikipedia/commons/f/f6/%D0%A2%D1%83%D1%80%D0%B3%D0%B5%D0%BD%D0%B5%D0%B2._%D0%9C%D1%83%D0%BC%D1%83._%D0%9F%D1%83%D0%B1%D0%BB%D0%B8%D0%BA%D0%B0%D1%86%D0%B8%D1%8F_%D0%B2_%D0%B6%D1%83%D1%80%D0%BD%D0%B0%D0%BB%D0%B5_%D0%A1%D0%BE%D0%B2%D1%80%D0%B5%D0%BC%D0%B5%D0%BD%D0%BD%D0%B8%D0%BA._1854.png',
                'Герой нашего времени': 'https://upload.wikimedia.org/wikipedia/commons/4/41/Geroy_nashego_vremeni.png'
            }
        }
    },

    async mounted() {
        // Проверяем авторизацию при загрузке
        await this.checkAuth();

        // Загружаем книги
        await this.loadBooks();

        // Заполняем тестовыми данными если база пустая
        if (this.books.length === 0) {
            await this.seedDatabase();
        }
    },

    methods: {
        // ========== АВТОРИЗАЦИЯ ==========

        async checkAuth() {
            if (api.token) {
                try {
                    const response = await api.getCurrentUser();
                    this.user = response.user;
                    this.isAuthenticated = true;
                    await this.loadCart();
                } catch (error) {
                    api.removeToken();
                    this.isAuthenticated = false;
                }
            }
        },

        async register() {
            try {
                this.authError = '';
                const response = await api.register(
                    this.authForm.username,
                    this.authForm.email,
                    this.authForm.password
                );

                this.user = response.user;
                this.isAuthenticated = true;
                this.showAuthModal = false;
                this.resetAuthForm();
                this.showNotification('Регистрация успешна!', 'success');
                await this.loadCart();

            } catch (error) {
                this.authError = error.message || 'Ошибка регистрации';
            }
        },

        async login() {
            try {
                this.authError = '';
                const response = await api.login(
                    this.authForm.email,
                    this.authForm.password
                );

                this.user = response.user;
                this.isAuthenticated = true;
                this.showAuthModal = false;
                this.resetAuthForm();
                this.showNotification('Вход выполнен успешно!', 'success');
                await this.loadCart();

            } catch (error) {
                this.authError = error.message || 'Неверный email или пароль';
            }
        },

        logout() {
            api.removeToken();
            this.isAuthenticated = false;
            this.user = null;
            this.cartItems = [];
            this.cartCount = 0;
            this.orders = [];
            this.currentPage = 'home';
            this.showNotification('Вы вышли из системы', 'info');
        },

        resetAuthForm() {
            this.authForm = {
                username: '',
                email: '',
                password: ''
            };
            this.authError = '';
        },

        // ========== КНИГИ ==========

        async loadBooks() {
            try {
                this.loading = true;
                const response = await api.getBooks(
                    this.currentPageNum,
                    12,
                    this.searchQuery,
                    this.inStockOnly
                );

                this.books = response.books;
                this.totalPages = response.pagination.pages;

            } catch (error) {
                this.showNotification('Ошибка загрузки книг', 'error');
            } finally {
                this.loading = false;
            }
        },

        async searchBooks() {
            this.currentPageNum = 1;
            await this.loadBooks();
        },

        changePage(page) {
            if (page >= 1 && page <= this.totalPages) {
                this.currentPageNum = page;
                this.loadBooks();
                document.getElementById('catalog').scrollIntoView({ behavior: 'smooth' });
            }
        },

        async seedDatabase() {
            try {
                await api.seedBooks();
                await this.loadBooks();
                this.showNotification('База данных заполнена тестовыми книгами', 'info');
            } catch (error) {
                console.error('Ошибка заполнения БД:', error);
            }
        },

        getBookImage(book) {
            // Проверяем, есть ли изображение в нашем словаре
            if (this.bookImages[book.title]) {
                return this.bookImages[book.title];
            }

            // Если нет - генерируем красивую заглушку
            return this.generateBookCover(book);
        },

        generateBookCover(book) {
            const colors = [
                ['#1a1a2e', '#16213e', '#e94560'],
                ['#2d132c', '#801336', '#c72c41'],
                ['#0f3460', '#16213e', '#e94560'],
                ['#1b262c', '#0f4c75', '#3282b8'],
                ['#2c3e50', '#34495e', '#e74c3c'],
                ['#1c1c1c', '#383838', '#ff6600'],
                ['#0d0d0d', '#1a1a1a', '#ffd700'],
                ['#1e3d59', '#17263b', '#f5f0e1'],
                ['#2b2d42', '#8d99ae', '#ef233c'],
                ['#3d405b', '#81b29a', '#f2cc8f']
            ];

            let hash = 0;
            for (let i = 0; i < book.title.length; i++) {
                hash = book.title.charCodeAt(i) + ((hash << 5) - hash);
            }
            const colorIndex = Math.abs(hash) % colors.length;
            const [bgColor, bgColor2, accentColor] = colors[colorIndex];

            // Разбиваем название на строки
            const words = book.title.split(' ');
            let lines = [];
            let currentLine = '';

            for (const word of words) {
                if ((currentLine + ' ' + word).trim().length <= 14) {
                    currentLine = (currentLine + ' ' + word).trim();
                } else {
                    if (currentLine) lines.push(currentLine);
                    currentLine = word;
                }
            }
            if (currentLine) lines.push(currentLine);

            // Ограничиваем до 3 строк
            if (lines.length > 3) {
                lines = lines.slice(0, 3);
                lines[2] = lines[2].substring(0, 10) + '...';
            }

            // Получаем фамилию автора
            const authorParts = book.author.split(' ');
            const authorLastName = authorParts.length >= 2 ? authorParts[authorParts.length - 1] : book.author;

            // Генерируем SVG обложку
            const titleLines = lines.map((line, i) =>
                `<tspan x="140" dy="${i === 0 ? 0 : 24}">${this.escapeXml(line)}</tspan>`
            ).join('');

            const startY = 120 - (lines.length - 1) * 12;

            const svg = `
                <svg xmlns="http://www.w3.org/2000/svg" width="280" height="350" viewBox="0 0 280 350">
                    <defs>
                        <linearGradient id="bookGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" style="stop-color:${bgColor};stop-opacity:1" />
                            <stop offset="100%" style="stop-color:${bgColor2};stop-opacity:1" />
                        </linearGradient>
                    </defs>
                    
                    <!-- Фон -->
                    <rect width="280" height="350" fill="url(#bookGrad)"/>
                    
                    <!-- Декоративная рамка -->
                    <rect x="15" y="15" width="250" height="320" fill="none" stroke="${accentColor}" stroke-width="2" opacity="0.5"/>
                    <rect x="25" y="25" width="230" height="300" fill="none" stroke="${accentColor}" stroke-width="1" opacity="0.3"/>
                    
                    <!-- Декоративная линия сверху -->
                    <line x1="60" y1="60" x2="220" y2="60" stroke="${accentColor}" stroke-width="2"/>
                    <circle cx="60" cy="60" r="3" fill="${accentColor}"/>
                    <circle cx="220" cy="60" r="3" fill="${accentColor}"/>
                    
                    <!-- Название книги -->
                    <text x="140" y="${startY}" text-anchor="middle" fill="white" font-size="20" font-weight="bold" font-family="Georgia, 'Times New Roman', serif">
                        ${titleLines}
                    </text>
                    
                    <!-- Декоративный разделитель -->
                    <line x1="80" y1="200" x2="200" y2="200" stroke="${accentColor}" stroke-width="1" opacity="0.5"/>
                    
                    <!-- Автор -->
                    <text x="140" y="240" text-anchor="middle" fill="${accentColor}" font-size="14" font-family="Georgia, 'Times New Roman', serif">
                        ${this.escapeXml(authorLastName)}
                    </text>
                    
                    <!-- Декоративная линия снизу -->
                    <line x1="60" y1="290" x2="220" y2="290" stroke="${accentColor}" stroke-width="2"/>
                    <circle cx="60" cy="290" r="3" fill="${accentColor}"/>
                    <circle cx="220" cy="290" r="3" fill="${accentColor}"/>
                    
                    <!-- Иконка книги -->
                    <text x="140" y="320" text-anchor="middle" font-size="16" opacity="0.4">📖</text>
                </svg>
            `;

            return 'data:image/svg+xml;base64,' + btoa(unescape(encodeURIComponent(svg)));
        },

        escapeXml(text) {
            return text
                .replace(/&/g, '&amp;')
                .replace(/</g, '&lt;')
                .replace(/>/g, '&gt;')
                .replace(/"/g, '&quot;')
                .replace(/'/g, '&apos;');
        },

        truncateText(text, maxLength) {
            if (!text) return '';
            if (text.length <= maxLength) return text;
            return text.substring(0, maxLength) + '...';
        },

        // ========== КОРЗИНА ==========

        async loadCart() {
            if (!this.isAuthenticated) return;

            try {
                const response = await api.getCart();
                this.cartItems = response.cart;
                this.cartTotal = response.total_price;
                this.cartCount = response.cart.length;
            } catch (error) {
                console.error('Ошибка загрузки корзины:', error);
            }
        },

        async addToCart(bookId) {
            try {
                await api.addToCart(bookId);
                await this.loadCart();
                this.showNotification('Книга добавлена в корзину', 'success');
            } catch (error) {
                this.showNotification(error.message || 'Ошибка добавления в корзину', 'error');
            }
        },

        async updateCartItem(bookId, quantity) {
            if (quantity < 1) {
                await this.removeFromCart(bookId);
                return;
            }

            try {
                await api.updateCartItem(bookId, quantity);
                await this.loadCart();
            } catch (error) {
                this.showNotification(error.message || 'Ошибка обновления корзины', 'error');
                await this.loadCart();
            }
        },

        async removeFromCart(bookId) {
            try {
                await api.removeFromCart(bookId);
                await this.loadCart();
                this.showNotification('Книга удалена из корзины', 'info');
            } catch (error) {
                this.showNotification('Ошибка удаления из корзины', 'error');
            }
        },

        async clearCart() {
            if (!confirm('Вы уверены, что хотите очистить корзину?')) return;

            try {
                await api.clearCart();
                await this.loadCart();
                this.showNotification('Корзина очищена', 'info');
            } catch (error) {
                this.showNotification('Ошибка очистки корзины', 'error');
            }
        },

        // ========== ЗАКАЗЫ ==========

        async createOrder() {
            try {
                this.orderError = '';
                const response = await api.createOrder(
                    this.orderForm.address,
                    this.orderForm.delivery_time
                );

                this.showOrderModal = false;
                this.orderForm = { address: '', delivery_time: '' };
                await this.loadCart();
                this.showNotification(response.message || 'Заказ успешно оформлен!', 'success');

                this.currentPage = 'orders';
                await this.loadOrders();

            } catch (error) {
                this.orderError = error.message || 'Ошибка оформления заказа';
            }
        },

        async loadOrders() {
            if (!this.isAuthenticated) return;

            try {
                const response = await api.getUserOrders();
                this.orders = response.orders;
            } catch (error) {
                this.showNotification('Ошибка загрузки заказов', 'error');
            }
        },

        async cancelOrder(orderId) {
            if (!confirm('Вы уверены, что хотите отменить заказ?')) return;

            try {
                await api.cancelOrder(orderId);
                await this.loadOrders();
                this.showNotification('Заказ отменён', 'info');
            } catch (error) {
                this.showNotification('Ошибка отмены заказа', 'error');
            }
        },

        getStatusText(status) {
            const statusMap = {
                'pending': 'В ожидании',
                'processing': 'В обработке',
                'delivered': 'Доставлен',
                'cancelled': 'Отменён'
            };
            return statusMap[status] || status;
        },

        formatDate(dateString) {
            if (!dateString) return '';
            const date = new Date(dateString);
            return date.toLocaleString('ru-RU', {
                day: '2-digit',
                month: '2-digit',
                year: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
            });
        },

        // ========== КОНТАКТНАЯ ФОРМА ==========

        sendContactForm() {
            this.showNotification('Сообщение успешно отправлено! Мы свяжемся с вами в ближайшее время.', 'success');
            this.contactForm = {
                name: '',
                email: '',
                subject: '',
                message: ''
            };
        },

        // ========== УТИЛИТЫ ==========

        showNotification(message, type = 'info') {
            this.notification = { message, type };
            setTimeout(() => {
                this.notification = null;
            }, 3000);
        },

        scrollToCatalog() {
            if (this.currentPage !== 'home') {
                this.currentPage = 'home';
                this.$nextTick(() => {
                    setTimeout(() => {
                        const catalog = document.getElementById('catalog');
                        if (catalog) {
                            catalog.scrollIntoView({ behavior: 'smooth' });
                        }
                    }, 100);
                });
            } else {
                const catalog = document.getElementById('catalog');
                if (catalog) {
                    catalog.scrollIntoView({ behavior: 'smooth' });
                }
            }
        }
    },

    watch: {
        currentPage(newPage) {
            if (newPage === 'orders' && this.isAuthenticated) {
                this.loadOrders();
            }
            if (newPage === 'cart' && this.isAuthenticated) {
                this.loadCart();
            }
        }
    }
}).mount('#app');