import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

# ===================== БАЗА ДАННЫХ =====================

class Database:
    def __init__(self):
        self.conn = sqlite3.connect("restaurant.db", check_same_thread=False)
        self.create_tables()
        self.add_test_data()
    
    def create_tables(self):
        """Создание таблиц"""
        cursor = self.conn.cursor()
        
        # Пользователи
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE,
                password TEXT,
                name TEXT,
                role TEXT DEFAULT 'client'
            )
        """)
        
        # Столики
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tables (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                number TEXT,
                seats INTEGER,
                price INTEGER,
                status TEXT DEFAULT 'free'
            )
        """)
        
        # Бронирования
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                table_id INTEGER,
                date TEXT,
                time TEXT,
                guests INTEGER,
                status TEXT DEFAULT 'active'
            )
        """)
        
        # Меню
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS menu (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                category TEXT,
                price REAL,
                description TEXT,
                available INTEGER DEFAULT 1
            )
        """)
        
        # Отзывы
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                rating INTEGER,
                comment TEXT,
                date TEXT
            )
        """)
        
        # Платежи
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                booking_id INTEGER,
                amount REAL,
                status TEXT DEFAULT 'pending',
                date TEXT
            )
        """)
        
        # Настройки системы
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT UNIQUE,
                value TEXT
            )
        """)
        
        self.conn.commit()
    
    def add_test_data(self):
        """Добавление тестовых данных"""
        cursor = self.conn.cursor()
        
        # Тестовый пользователь
        try:
            cursor.execute("INSERT OR IGNORE INTO users (email, password, name, role) VALUES (?, ?, ?, ?)",
                         ("admin@mail.ru", "123", "Админ", "admin"))
            cursor.execute("INSERT OR IGNORE INTO users (email, password, name) VALUES (?, ?, ?)",
                         ("user@mail.ru", "123", "Иван"))
        except Exception as e:
            print(f"Ошибка при добавлении пользователей: {e}")
        
        # Тестовые столики
        tables = [
            ("Столик 1", 2, 500),
            ("Столик 2", 4, 800),
            ("VIP 1", 4, 1500),
            ("Столик 3", 6, 1200),
            ("Столик 4", 2, 500),
        ]
        
        for table in tables:
            try:
                cursor.execute("INSERT OR IGNORE INTO tables (number, seats, price) VALUES (?, ?, ?)", table)
            except Exception as e:
                print(f"Ошибка при добавлении столика: {e}")
        
        # Тестовое меню
        menu_items = [
            ("Салат Цезарь", "Салаты", 450, "Свежий салат с курицей и соусом цезарь"),
            ("Борщ", "Супы", 350, "Традиционный украинский борщ"),
            ("Стейк Рибай", "Горячее", 1200, "Стейк из говядины с овощами"),
            ("Пицца Маргарита", "Пицца", 800, "Классическая пицца с помидорами и сыром"),
            ("Кофе Латте", "Напитки", 200, "Ароматный кофе с молоком"),
        ]
        
        for item in menu_items:
            try:
                cursor.execute("INSERT OR IGNORE INTO menu (name, category, price, description) VALUES (?, ?, ?, ?)", item)
            except Exception as e:
                print(f"Ошибка при добавлении меню: {e}")
        
        # Настройки по умолчанию
        default_settings = [
            ("work_hours", "10:00-22:00"),
            ("booking_rules", "Бронирование на 2 часа. Отмена за 1 час."),
            ("prepayment", "300"),
            ("max_guests", "10"),
        ]
        
        for key, value in default_settings:
            try:
                cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (key, value))
            except Exception as e:
                print(f"Ошибка при добавлении настроек: {e}")
        
        self.conn.commit()
        print("Тестовые данные добавлены в базу данных")
    
    def login(self, email, password):
        """Проверка логина и пароля"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password))
        return cursor.fetchone()
    
    def get_tables(self):
        """Получение всех столиков"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM tables ORDER BY number")
        return cursor.fetchall()
    
    def add_table(self, number, seats, price):
        """Добавление столика"""
        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO tables (number, seats, price) VALUES (?, ?, ?)", 
                     (number, seats, price))
        self.conn.commit()
        return cursor.lastrowid
    
    def update_table(self, table_id, number, seats, price):
        """Обновление столика"""
        cursor = self.conn.cursor()
        cursor.execute("UPDATE tables SET number=?, seats=?, price=? WHERE id=?", 
                     (number, seats, price, table_id))
        self.conn.commit()
    
    def delete_table(self, table_id):
        """Удаление столика"""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM tables WHERE id=?", (table_id,))
        self.conn.commit()
    
    def add_booking(self, user_id, table_id, date, time, guests):
        """Добавление бронирования"""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO bookings (user_id, table_id, date, time, guests)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, table_id, date, time, guests))
        cursor.execute("UPDATE tables SET status='booked' WHERE id=?", (table_id,))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_user_bookings(self, user_id):
        """Получение бронирований пользователя"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT b.*, t.number, t.price 
            FROM bookings b 
            JOIN tables t ON b.table_id = t.id 
            WHERE b.user_id=?
        """, (user_id,))
        return cursor.fetchall()
    
    def get_all_bookings(self):
        """Получение всех бронирований"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT b.id, u.name, t.number, b.date, b.time, b.guests, b.status
            FROM bookings b
            JOIN users u ON b.user_id = u.id
            JOIN tables t ON b.table_id = t.id
            ORDER BY b.date DESC, b.time DESC
        """)
        return cursor.fetchall()
    
    def update_booking_status(self, booking_id, status):
        """Обновление статуса бронирования"""
        cursor = self.conn.cursor()
        cursor.execute("UPDATE bookings SET status=? WHERE id=?", (status, booking_id))
        
        # Если бронь отменена, освобождаем столик
        if status == 'cancelled':
            cursor.execute("""
                UPDATE tables SET status='free' WHERE id=(
                    SELECT table_id FROM bookings WHERE id=?
                )
            """, (booking_id,))
        self.conn.commit()
    
    def get_menu(self):
        """Получение меню"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM menu WHERE available=1 ORDER BY category, name")
        return cursor.fetchall()
    
    def add_menu_item(self, name, category, price, description):
        """Добавление блюда в меню"""
        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO menu (name, category, price, description) VALUES (?, ?, ?, ?)",
                     (name, category, price, description))
        self.conn.commit()
    
    def update_menu_item(self, item_id, name, category, price, description, available):
        """Обновление блюда в меню"""
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE menu SET name=?, category=?, price=?, description=?, available=?
            WHERE id=?
        """, (name, category, price, description, available, item_id))
        self.conn.commit()
    
    def add_review(self, user_id, rating, comment):
        """Добавление отзыва"""
        cursor = self.conn.cursor()
        date = datetime.now().strftime("%d.%m.%Y %H:%M")
        cursor.execute("INSERT INTO reviews (user_id, rating, comment, date) VALUES (?, ?, ?, ?)",
                     (user_id, rating, comment, date))
        self.conn.commit()
    
    def get_reviews(self):
        """Получение всех отзывов"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT r.rating, r.comment, r.date, u.name
            FROM reviews r
            JOIN users u ON r.user_id = u.id
            ORDER BY r.date DESC
        """)
        return cursor.fetchall()
    
    def add_payment(self, booking_id, amount):
        """Добавление платежа"""
        cursor = self.conn.cursor()
        date = datetime.now().strftime("%d.%m.%Y %H:%M")
        cursor.execute("INSERT INTO payments (booking_id, amount, date) VALUES (?, ?, ?)",
                     (booking_id, amount, date))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_user_payments(self, user_id):
        """Получение платежей пользователя"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT p.*, b.date, b.time, t.number
            FROM payments p
            JOIN bookings b ON p.booking_id = b.id
            JOIN tables t ON b.table_id = t.id
            WHERE b.user_id=?
            ORDER BY p.date DESC
        """, (user_id,))
        return cursor.fetchall()
    
    def get_settings(self):
        """Получение настроек"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT key, value FROM settings")
        return dict(cursor.fetchall())
    
    def update_setting(self, key, value):
        """Обновление настройки"""
        cursor = self.conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value))
        self.conn.commit()
    
    def get_hall_statistics(self):
        """Статистика по загрузке зала"""
        cursor = self.conn.cursor()
        
        # Общая статистика
        cursor.execute("SELECT COUNT(*) FROM tables")
        total_tables = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM tables WHERE status='free'")
        free_tables = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM tables WHERE status='booked'")
        booked_tables = cursor.fetchone()[0]
        
        # Статистика по дням
        cursor.execute("""
            SELECT date, COUNT(*) as bookings_count
            FROM bookings
            WHERE status='active'
            GROUP BY date
            ORDER BY date DESC
            LIMIT 7
        """)
        daily_stats = cursor.fetchall()
        
        return {
            'total_tables': total_tables,
            'free_tables': free_tables,
            'booked_tables': booked_tables,
            'occupancy_rate': ((booked_tables / total_tables) * 100) if total_tables > 0 else 0,
            'daily_stats': daily_stats
        }
    
    def get_all_users(self):
        """Получение всех пользователей"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT id, name, email, role FROM users ORDER BY name")
        return cursor.fetchall()

# ===================== ГЛАВНОЕ ПРИЛОЖЕНИЕ =====================

class TableBookerApp:
    def __init__(self):
        print("Инициализация приложения...")
        self.root = tk.Tk()
        self.root.title("TableBooker - Бронирование столиков")
        self.root.geometry("900x700")
        
        self.db = Database()
        self.current_user = None
        self.main_frame = None
        
        self.show_login()
    
    def run(self):
        print("Запуск главного цикла...")
        self.root.mainloop()
    
    def clear_window(self):
        """Очистка всех виджетов в окне"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    # ============ ЭКРАН ВХОДА ============
    def show_login(self):
        print("Показ экрана входа...")
        self.clear_window()
        
        # Заголовок
        title_label = tk.Label(self.root, text="TableBooker", font=("Arial", 24, "bold"))
        title_label.pack(pady=30)
        
        subtitle_label = tk.Label(self.root, text="Система бронирования столиков", font=("Arial", 12))
        subtitle_label.pack(pady=5)
        
        # Фрейм для формы
        form_frame = tk.Frame(self.root)
        form_frame.pack(pady=40)
        
        # Email
        tk.Label(form_frame, text="Email:", font=("Arial", 11)).grid(row=0, column=0, pady=10, sticky="e")
        self.email_entry = tk.Entry(form_frame, width=30, font=("Arial", 11))
        self.email_entry.grid(row=0, column=1, pady=10, padx=10)
        self.email_entry.insert(0, "user@mail.ru")
        
        # Пароль
        tk.Label(form_frame, text="Пароль:", font=("Arial", 11)).grid(row=1, column=0, pady=10, sticky="e")
        self.pass_entry = tk.Entry(form_frame, width=30, font=("Arial", 11), show="*")
        self.pass_entry.grid(row=1, column=1, pady=10, padx=10)
        self.pass_entry.insert(0, "123")
        
        # Кнопки
        button_frame = tk.Frame(form_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=20)
        
        tk.Button(button_frame, text="Войти", command=self.login, 
                 width=15, bg="#4CAF50", fg="white", font=("Arial", 11)).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="Войти как админ", command=self.login_as_admin,
                 width=15, bg="#2196F3", fg="white", font=("Arial", 11)).pack(side=tk.LEFT, padx=5)
    
    def login_as_admin(self):
        """Заполнить поля для входа как администратор"""
        self.email_entry.delete(0, tk.END)
        self.pass_entry.delete(0, tk.END)
        self.email_entry.insert(0, "admin@mail.ru")
        self.pass_entry.insert(0, "123")
    
    def login(self):
        """Обработка входа пользователя"""
        email = self.email_entry.get()
        password = self.pass_entry.get()
        
        if not email or not password:
            messagebox.showerror("Ошибка", "Введите email и пароль")
            return
        
        user = self.db.login(email, password)
        
        if user:
            print(f"Успешный вход: {user[3]}")
            self.current_user = {
                'id': user[0],
                'email': user[1],
                'name': user[3],
                'role': user[4]
            }
            
            if user[4] == 'admin':
                self.show_admin_panel()
            else:
                self.show_client_panel()
        else:
            messagebox.showerror("Ошибка", "Неверный email или пароль")
    
    # ============ ПАНЕЛЬ КЛИЕНТА ============
    def show_client_panel(self):
        """Показать панель клиента"""
        self.clear_window()
        
        # Верхняя панель
        header_frame = tk.Frame(self.root, bg="#2c3e50", height=60)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        welcome_label = tk.Label(header_frame, text=f"Клиент: {self.current_user['name']}", 
                               font=("Arial", 14, "bold"), bg="#2c3e50", fg="white")
        welcome_label.pack(side=tk.LEFT, padx=20, pady=20)
        
        logout_btn = tk.Button(header_frame, text="Выйти", command=self.show_login,
                              bg="#e74c3c", fg="white", font=("Arial", 10))
        logout_btn.pack(side=tk.RIGHT, padx=20, pady=10)
        
        # Панель навигации
        nav_frame = tk.Frame(self.root, bg="#ecf0f1", height=40)
        nav_frame.pack(fill=tk.X)
        
        buttons = [
            ("🔄 Бронировать", self.show_booking),
            ("📋 Мои брони", self.show_my_bookings),
            ("💳 Оплата", self.show_payments),
            ("📖 Меню", self.show_menu),
            ("⭐ Отзывы", self.show_reviews)
        ]
        
        for text, command in buttons:
            tk.Button(nav_frame, text=text, command=command,
                     bg="#3498db", fg="white", font=("Arial", 10)).pack(side=tk.LEFT, padx=5, pady=5)
        
        # Основная область
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Показать экран бронирования по умолчанию
        self.show_booking()
    
    def show_booking(self):
        """Показать экран бронирования столиков"""
        if self.main_frame:
            for widget in self.main_frame.winfo_children():
                widget.destroy()
        
        tk.Label(self.main_frame, text="Выберите столик для бронирования:", 
                font=("Arial", 16, "bold")).pack(pady=10)
        
        # Получить список столиков
        tables = self.db.get_tables()
        
        if not tables:
            tk.Label(self.main_frame, text="Нет доступных столиков", 
                    font=("Arial", 12)).pack(pady=50)
            return
        
        # Создать фрейм для прокрутки
        canvas = tk.Canvas(self.main_frame)
        scrollbar = tk.Scrollbar(self.main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Отобразить каждый столик
        for table in tables:
            table_id, number, seats, price, status = table
            
            table_frame = tk.Frame(scrollable_frame, relief=tk.RAISED, borderwidth=1, bg="white")
            table_frame.pack(fill=tk.X, pady=5, padx=10)
            
            info_text = f"{number} | Мест: {seats} | Цена: {price} руб."
            tk.Label(table_frame, text=info_text, font=("Arial", 11), 
                    bg="white").pack(side=tk.LEFT, padx=10, pady=10)
            
            if status == "free":
                tk.Label(table_frame, text="СВОБОДЕН", fg="green", 
                        font=("Arial", 10, "bold"), bg="white").pack(side=tk.LEFT, padx=10)
                
                tk.Button(table_frame, text="Забронировать", 
                         command=lambda t=table_id: self.book_table(t),
                         bg="#27ae60", fg="white").pack(side=tk.RIGHT, padx=10, pady=5)
            else:
                tk.Label(table_frame, text="ЗАНЯТ", fg="red", 
                        font=("Arial", 10, "bold"), bg="white").pack(side=tk.RIGHT, padx=10)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def book_table(self, table_id):
        """Окно для бронирования столика"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Бронирование столика")
        dialog.geometry("400x350")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Центрировать окно
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (dialog.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        tk.Label(dialog, text="Бронирование столика", 
                font=("Arial", 14, "bold")).pack(pady=15)
        
        # Форма
        form_frame = tk.Frame(dialog)
        form_frame.pack(pady=10, padx=30)
        
        tk.Label(form_frame, text="Дата (ДД.ММ.ГГГГ):").grid(row=0, column=0, pady=10, sticky="w")
        date_entry = tk.Entry(form_frame, width=20)
        date_entry.grid(row=0, column=1, pady=10, padx=10)
        date_entry.insert(0, datetime.now().strftime("%d.%m.%Y"))
        
        tk.Label(form_frame, text="Время (ЧЧ:ММ):").grid(row=1, column=0, pady=10, sticky="w")
        time_entry = tk.Entry(form_frame, width=20)
        time_entry.grid(row=1, column=1, pady=10, padx=10)
        time_entry.insert(0, "19:00")
        
        tk.Label(form_frame, text="Количество гостей:").grid(row=2, column=0, pady=10, sticky="w")
        guests_var = tk.IntVar(value=2)
        tk.Spinbox(form_frame, from_=1, to=10, textvariable=guests_var, width=18).grid(row=2, column=1, pady=10, padx=10)
        
        def confirm():
            date = date_entry.get()
            time = time_entry.get()
            guests = guests_var.get()
            
            if not date or not time:
                messagebox.showerror("Ошибка", "Заполните все поля")
                return
            
            try:
                booking_id = self.db.add_booking(self.current_user['id'], table_id, date, time, guests)
                messagebox.showinfo("Успех", f"Столик успешно забронирован!\nНомер брони: {booking_id}")
                dialog.destroy()
                self.show_booking()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")
        
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Подтвердить", command=confirm,
                 bg="#27ae60", fg="white", width=15).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="Отмена", command=dialog.destroy,
                 bg="#e74c3c", fg="white", width=10).pack(side=tk.LEFT, padx=10)
    
    def show_my_bookings(self):
        """Показать бронирования пользователя"""
        if self.main_frame:
            for widget in self.main_frame.winfo_children():
                widget.destroy()
        
        tk.Label(self.main_frame, text="Мои бронирования", 
                font=("Arial", 16, "bold")).pack(pady=10)
        
        bookings = self.db.get_user_bookings(self.current_user['id'])
        
        if not bookings:
            tk.Label(self.main_frame, text="У вас нет активных бронирований",
                    font=("Arial", 12)).pack(pady=50)
            return
        
        # Фрейм для прокрутки
        canvas = tk.Canvas(self.main_frame)
        scrollbar = tk.Scrollbar(self.main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        for book in bookings:
            book_id, user_id, table_id, date, time, guests, status, number, price = book
            
            frame = tk.Frame(scrollable_frame, relief=tk.GROOVE, borderwidth=1, bg="white")
            frame.pack(fill=tk.X, pady=5, padx=10)
            
            info = f"Столик {number} | {date} {time} | Гостей: {guests} | {price} руб."
            tk.Label(frame, text=info, font=("Arial", 11), bg="white").pack(padx=10, pady=8)
            
            if status == "active":
                tk.Button(frame, text="Отменить", 
                         command=lambda b=book_id: self.cancel_booking(b),
                         bg="#e74c3c", fg="white").pack(side=tk.RIGHT, padx=10, pady=5)
                
                tk.Button(frame, text="Оплатить", 
                         command=lambda b=book_id, p=price: self.make_payment(b, p),
                         bg="#27ae60", fg="white").pack(side=tk.RIGHT, padx=5, pady=5)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def cancel_booking(self, booking_id):
        """Отменить бронирование"""
        if messagebox.askyesno("Подтверждение", "Отменить бронирование?"):
            try:
                self.db.update_booking_status(booking_id, 'cancelled')
                messagebox.showinfo("Успех", "Бронирование отменено")
                self.show_my_bookings()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")
    
    def show_payments(self):
        """Показать платежи"""
        if self.main_frame:
            for widget in self.main_frame.winfo_children():
                widget.destroy()
        
        tk.Label(self.main_frame, text="Мои платежи", 
                font=("Arial", 16, "bold")).pack(pady=10)
        
        payments = self.db.get_user_payments(self.current_user['id'])
        
        if not payments:
            tk.Label(self.main_frame, text="Нет платежей",
                    font=("Arial", 12)).pack(pady=50)
            return
        
        # Таблица платежей
        columns = ("ID", "Столик", "Дата/время", "Сумма", "Статус")
        tree = ttk.Treeview(self.main_frame, columns=columns, show="headings", height=10)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor="center")
        
        for pay in payments:
            tree.insert("", tk.END, values=pay[0:1] + (pay[5], pay[3], pay[2], pay[3]))
        
        scrollbar = ttk.Scrollbar(self.main_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def make_payment(self, booking_id, amount):
        """Создать платеж"""
        if messagebox.askyesno("Оплата", f"Оплатить {amount} руб.?"):
            try:
                payment_id = self.db.add_payment(booking_id, amount)
                messagebox.showinfo("Успех", f"Платеж #{payment_id} создан")
                self.show_my_bookings()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")
    
    def show_menu(self):
        """Показать меню ресторана"""
        if self.main_frame:
            for widget in self.main_frame.winfo_children():
                widget.destroy()
        
        tk.Label(self.main_frame, text="Меню ресторана", 
                font=("Arial", 16, "bold")).pack(pady=10)
        
        menu_items = self.db.get_menu()
        
        if not menu_items:
            tk.Label(self.main_frame, text="Меню пусто",
                    font=("Arial", 12)).pack(pady=50)
            return
        
        # Фрейм для прокрутки
        canvas = tk.Canvas(self.main_frame)
        scrollbar = tk.Scrollbar(self.main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        current_category = ""
        for item in menu_items:
            item_id, name, category, price, description, available = item
            
            if category != current_category:
                current_category = category
                tk.Label(scrollable_frame, text=category, 
                        font=("Arial", 14, "bold"), fg="#2c3e50").pack(pady=(10, 5), anchor="w")
            
            frame = tk.Frame(scrollable_frame, relief=tk.GROOVE, borderwidth=1, bg="white")
            frame.pack(fill=tk.X, pady=2, padx=10)
            
            info_text = f"{name} - {price} руб."
            tk.Label(frame, text=info_text, font=("Arial", 11, "bold"), 
                    bg="white").pack(anchor="w", padx=10, pady=5)
            
            tk.Label(frame, text=description, font=("Arial", 9), 
                    bg="white", fg="#666").pack(anchor="w", padx=10, pady=(0, 5))
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def show_reviews(self):
        """Показать и оставить отзыв"""
        if self.main_frame:
            for widget in self.main_frame.winfo_children():
                widget.destroy()
        
        tk.Label(self.main_frame, text="Отзывы о ресторане", 
                font=("Arial", 16, "bold")).pack(pady=10)
        
        # Форма для отзыва
        form_frame = tk.Frame(self.main_frame, bg="#f8f9fa", relief=tk.RAISED, borderwidth=1)
        form_frame.pack(pady=10, padx=20, fill=tk.X)
        
        tk.Label(form_frame, text="Оставьте отзыв:", 
                font=("Arial", 12, "bold"), bg="#f8f9fa").pack(pady=10)
        
        tk.Label(form_frame, text="Оценка:", bg="#f8f9fa").pack(anchor="w", padx=20)
        rating_var = tk.IntVar(value=5)
        rating_frame = tk.Frame(form_frame, bg="#f8f9fa")
        rating_frame.pack(padx=20, pady=5)
        
        for i in range(1, 6):
            tk.Radiobutton(rating_frame, text=str(i), variable=rating_var, 
                          value=i, bg="#f8f9fa").pack(side=tk.LEFT, padx=5)
        
        tk.Label(form_frame, text="Комментарий:", bg="#f8f9fa").pack(anchor="w", padx=20, pady=(10, 0))
        comment_text = tk.Text(form_frame, height=4, width=50, font=("Arial", 10))
        comment_text.pack(padx=20, pady=5)
        
        def submit_review():
            rating = rating_var.get()
            comment = comment_text.get("1.0", tk.END).strip()
            
            if not comment:
                messagebox.showerror("Ошибка", "Введите комментарий")
                return
            
            try:
                self.db.add_review(self.current_user['id'], rating, comment)
                messagebox.showinfo("Успех", "Отзыв добавлен")
                comment_text.delete("1.0", tk.END)
                show_existing_reviews()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")
        
        tk.Button(form_frame, text="Отправить отзыв", command=submit_review,
                 bg="#27ae60", fg="white").pack(pady=10)
        
        # Показать существующие отзывы
        def show_existing_reviews():
            for widget in reviews_frame.winfo_children():
                widget.destroy()
            
            reviews = self.db.get_reviews()
            
            if not reviews:
                tk.Label(reviews_frame, text="Пока нет отзывов",
                        font=("Arial", 12)).pack(pady=20)
                return
            
            for review in reviews:
                rating, comment, date, name = review
                
                review_frame = tk.Frame(reviews_frame, relief=tk.GROOVE, 
                                      borderwidth=1, bg="white")
                review_frame.pack(fill=tk.X, pady=5, padx=10)
                
                header = f"{name} | {date} | Оценка: {'★' * rating}{'☆' * (5 - rating)}"
                tk.Label(review_frame, text=header, font=("Arial", 10, "bold"), 
                        bg="white").pack(anchor="w", padx=10, pady=(5, 0))
                
                tk.Label(review_frame, text=comment, font=("Arial", 10), 
                        bg="white", wraplength=600, justify="left").pack(
                        anchor="w", padx=10, pady=(0, 5))
        
        tk.Label(self.main_frame, text="Последние отзывы:", 
                font=("Arial", 12, "bold")).pack(pady=(20, 10))
        
        reviews_frame = tk.Frame(self.main_frame)
        reviews_frame.pack(fill=tk.BOTH, expand=True, padx=20)
        
        show_existing_reviews()
    
    # ============ ПАНЕЛЬ АДМИНИСТРАТОРА ============
    def show_admin_panel(self):
        """Показать панель администратора"""
        self.clear_window()
        
        tk.Label(self.root, text="Панель администратора", 
                font=("Arial", 20, "bold")).pack(pady=20)
        
        tk.Label(self.root, text=f"Администратор: {self.current_user['name']}",
                font=("Arial", 12)).pack(pady=5)
        
        # Кнопки меню
        menu_frame = tk.Frame(self.root)
        menu_frame.pack(pady=30)
        
        admin_buttons = [
            ("🏢 Схема зала", self.admin_manage_tables),
            ("📋 Бронирования", self.admin_view_bookings),
            ("📊 Статистика", self.admin_view_stats),
            ("🍽️ Управление меню", self.admin_manage_menu),
            ("⚙️ Настройки", self.admin_settings),
            ("👥 Клиенты", self.admin_manage_clients),
            ("🚪 Выйти", self.show_login)
        ]
        
        for text, command in admin_buttons:
            tk.Button(menu_frame, text=text, command=command,
                     width=25, height=2, bg="#34495e", fg="white",
                     font=("Arial", 11)).pack(pady=8)
    
    def admin_manage_tables(self):
        """Управление столиками"""
        self.clear_window()
        
        tk.Button(self.root, text="← Назад", command=self.show_admin_panel,
                 bg="#7f8c8d", fg="white").pack(anchor=tk.NW, padx=10, pady=10)
        
        tk.Label(self.root, text="Управление столиками", 
                font=("Arial", 18, "bold")).pack(pady=10)
        
        # Кнопки управления
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Добавить столик", command=self.admin_add_table,
                 bg="#27ae60", fg="white", width=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="Обновить список", 
                 command=self.admin_manage_tables, bg="#3498db", fg="white", width=15).pack(side=tk.LEFT, padx=5)
        
        # Таблица столиков
        columns = ("ID", "Номер", "Мест", "Цена", "Статус")
        tree = ttk.Treeview(self.root, columns=columns, show="headings", height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor="center")
        
        # Заполнить данными
        tables = self.db.get_tables()
        for table in tables:
            tree.insert("", tk.END, values=table, tags=(table[0],))
        
        # Прокрутка
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Кнопки редактирования
        edit_frame = tk.Frame(self.root)
        edit_frame.pack(pady=10)
        
        def edit_selected():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Внимание", "Выберите столик для редактирования")
                return
            
            item = tree.item(selected[0])
            table_id = item['tags'][0]
            self.admin_edit_table(table_id)
        
        def delete_selected():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Внимание", "Выберите столик для удаления")
                return
            
            item = tree.item(selected[0])
            table_id = item['tags'][0]
            
            if messagebox.askyesno("Подтверждение", "Удалить столик?"):
                try:
                    self.db.delete_table(table_id)
                    messagebox.showinfo("Успех", "Столик удален")
                    self.admin_manage_tables()
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")
        
        tk.Button(edit_frame, text="Редактировать", command=edit_selected,
                 bg="#f39c12", fg="white", width=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(edit_frame, text="Удалить", command=delete_selected,
                 bg="#e74c3c", fg="white", width=15).pack(side=tk.LEFT, padx=5)
    
    def admin_add_table(self):
        """Добавить новый столик"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить столик")
        dialog.geometry("350x250")
        
        tk.Label(dialog, text="Добавление нового столика", 
                font=("Arial", 12, "bold")).pack(pady=15)
        
        form_frame = tk.Frame(dialog)
        form_frame.pack(pady=10, padx=20)
        
        tk.Label(form_frame, text="Номер столика:").grid(row=0, column=0, pady=10, sticky="w")
        number_entry = tk.Entry(form_frame, width=20)
        number_entry.grid(row=0, column=1, pady=10, padx=10)
        
        tk.Label(form_frame, text="Количество мест:").grid(row=1, column=0, pady=10, sticky="w")
        seats_var = tk.IntVar(value=2)
        tk.Spinbox(form_frame, from_=1, to=20, textvariable=seats_var, width=18).grid(row=1, column=1, pady=10, padx=10)
        
        tk.Label(form_frame, text="Цена (руб.):").grid(row=2, column=0, pady=10, sticky="w")
        price_var = tk.IntVar(value=500)
        tk.Spinbox(form_frame, from_=100, to=10000, textvariable=price_var, width=18).grid(row=2, column=1, pady=10, padx=10)
        
        def add_table():
            number = number_entry.get()
            seats = seats_var.get()
            price = price_var.get()
            
            if not number:
                messagebox.showerror("Ошибка", "Введите номер столика")
                return
            
            try:
                self.db.add_table(number, seats, price)
                messagebox.showinfo("Успех", "Столик добавлен")
                dialog.destroy()
                self.admin_manage_tables()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")
        
        tk.Button(dialog, text="Добавить", command=add_table,
                 bg="#27ae60", fg="white", width=15).pack(pady=20)
    
    def admin_edit_table(self, table_id):
        """Редактировать столик"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Редактировать столик")
        dialog.geometry("350x250")
        
        # Получить данные столика
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM tables WHERE id=?", (table_id,))
        table = cursor.fetchone()
        
        if not table:
            dialog.destroy()
            return
        
        tk.Label(dialog, text="Редактирование столика", 
                font=("Arial", 12, "bold")).pack(pady=15)
        
        form_frame = tk.Frame(dialog)
        form_frame.pack(pady=10, padx=20)
        
        tk.Label(form_frame, text="Номер столика:").grid(row=0, column=0, pady=10, sticky="w")
        number_entry = tk.Entry(form_frame, width=20)
        number_entry.grid(row=0, column=1, pady=10, padx=10)
        number_entry.insert(0, table[1])
        
        tk.Label(form_frame, text="Количество мест:").grid(row=1, column=0, pady=10, sticky="w")
        seats_var = tk.IntVar(value=table[2])
        tk.Spinbox(form_frame, from_=1, to=20, textvariable=seats_var, width=18).grid(row=1, column=1, pady=10, padx=10)
        
        tk.Label(form_frame, text="Цена (руб.):").grid(row=2, column=0, pady=10, sticky="w")
        price_var = tk.IntVar(value=table[3])
        tk.Spinbox(form_frame, from_=100, to=10000, textvariable=price_var, width=18).grid(row=2, column=1, pady=10, padx=10)
        
        def update_table():
            number = number_entry.get()
            seats = seats_var.get()
            price = price_var.get()
            
            if not number:
                messagebox.showerror("Ошибка", "Введите номер столика")
                return
            
            try:
                self.db.update_table(table_id, number, seats, price)
                messagebox.showinfo("Успех", "Столик обновлен")
                dialog.destroy()
                self.admin_manage_tables()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")
        
        tk.Button(dialog, text="Сохранить", command=update_table,
                 bg="#27ae60", fg="white", width=15).pack(pady=20)
    
    def admin_view_bookings(self):
        """Просмотр всех бронирований"""
        self.clear_window()
        
        tk.Button(self.root, text="← Назад", command=self.show_admin_panel,
                 bg="#7f8c8d", fg="white").pack(anchor=tk.NW, padx=10, pady=10)
        
        tk.Label(self.root, text="Управление бронированиями", 
                font=("Arial", 18, "bold")).pack(pady=10)
        
        bookings = self.db.get_all_bookings()
        
        if not bookings:
            tk.Label(self.root, text="Нет бронирований", 
                    font=("Arial", 12)).pack(pady=50)
            return
        
        # Таблица
        columns = ("ID", "Клиент", "Столик", "Дата", "Время", "Гости", "Статус")
        tree = ttk.Treeview(self.root, columns=columns, show="headings", height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor="center")
        
        for book in bookings:
            tree.insert("", tk.END, values=book, tags=(book[0],))
        
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Кнопки управления статусом
        status_frame = tk.Frame(self.root)
        status_frame.pack(pady=10)
        
        def confirm_booking():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Внимание", "Выберите бронирование")
                return
            
            item = tree.item(selected[0])
            booking_id = item['tags'][0]
            
            try:
                self.db.update_booking_status(booking_id, 'confirmed')
                messagebox.showinfo("Успех", "Бронирование подтверждено")
                self.admin_view_bookings()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")
        
        def cancel_booking():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Внимание", "Выберите бронирование")
                return
            
            item = tree.item(selected[0])
            booking_id = item['tags'][0]
            
            if messagebox.askyesno("Подтверждение", "Отменить бронирование?"):
                try:
                    self.db.update_booking_status(booking_id, 'cancelled')
                    messagebox.showinfo("Успех", "Бронирование отменено")
                    self.admin_view_bookings()
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")
        
        tk.Button(status_frame, text="Подтвердить", command=confirm_booking,
                 bg="#27ae60", fg="white", width=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(status_frame, text="Отменить", command=cancel_booking,
                 bg="#e74c3c", fg="white", width=15).pack(side=tk.LEFT, padx=5)
    
    def admin_view_stats(self):
        """Статистика загрузки зала"""
        self.clear_window()
        
        tk.Button(self.root, text="← Назад", command=self.show_admin_panel,
                 bg="#7f8c8d", fg="white").pack(anchor=tk.NW, padx=10, pady=10)
        
        tk.Label(self.root, text="Статистика загрузки зала", 
                font=("Arial", 18, "bold")).pack(pady=10)
        
        stats = self.db.get_hall_statistics()
        
        # Основная статистика
        stats_frame = tk.Frame(self.root)
        stats_frame.pack(pady=20, padx=50)
        
        main_stats = [
            ("Всего столиков:", stats['total_tables']),
            ("Свободных:", stats['free_tables']),
            ("Забронированных:", stats['booked_tables']),
            ("Загруженность:", f"{stats['occupancy_rate']:.1f}%")
        ]
        
        for i, (label, value) in enumerate(main_stats):
            tk.Label(stats_frame, text=label, font=("Arial", 12), 
                    width=20, anchor="w").grid(row=i, column=0, pady=10, sticky="w")
            tk.Label(stats_frame, text=str(value), font=("Arial", 12, "bold"),
                    fg="#2c3e50").grid(row=i, column=1, pady=10, padx=20)
        
        # Статистика по дням
        tk.Label(self.root, text="Бронирования по дням (последние 7 дней):", 
                font=("Arial", 12, "bold")).pack(pady=(20, 10))
        
        daily_frame = tk.Frame(self.root)
        daily_frame.pack(pady=10, padx=50, fill=tk.X)
        
        if stats['daily_stats']:
            for date, count in stats['daily_stats']:
                frame = tk.Frame(daily_frame, bg="#ecf0f1")
                frame.pack(fill=tk.X, pady=2)
                
                tk.Label(frame, text=date, font=("Arial", 10), 
                        bg="#ecf0f1", width=15).pack(side=tk.LEFT, padx=10)
                
                tk.Label(frame, text=f"{count} бронирований", font=("Arial", 10, "bold"), 
                        bg="#ecf0f1", fg="#27ae60").pack(side=tk.LEFT, padx=10)
        else:
            tk.Label(daily_frame, text="Нет данных", font=("Arial", 11)).pack()
    
    def admin_manage_menu(self):
        """Управление меню ресторана"""
        self.clear_window()
        
        tk.Button(self.root, text="← Назад", command=self.show_admin_panel,
                 bg="#7f8c8d", fg="white").pack(anchor=tk.NW, padx=10, pady=10)
        
        tk.Label(self.root, text="Управление меню", 
                font=("Arial", 18, "bold")).pack(pady=10)
        
        # Кнопки управления
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Добавить блюдо", command=self.admin_add_menu_item,
                 bg="#27ae60", fg="white", width=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="Обновить список", 
                 command=self.admin_manage_menu, bg="#3498db", fg="white", width=15).pack(side=tk.LEFT, padx=5)
        
        # Таблица меню
        columns = ("ID", "Название", "Категория", "Цена", "Доступно")
        tree = ttk.Treeview(self.root, columns=columns, show="headings", height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor="center")
        
        # Заполнить данными
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM menu ORDER BY category, name")
        menu_items = cursor.fetchall()
        
        for item in menu_items:
            tree.insert("", tk.END, values=item, tags=(item[0],))
        
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def admin_add_menu_item(self):
        """Добавить блюдо в меню"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить блюдо")
        dialog.geometry("400x350")
        
        tk.Label(dialog, text="Добавление блюда", 
                font=("Arial", 12, "bold")).pack(pady=15)
        
        form_frame = tk.Frame(dialog)
        form_frame.pack(pady=10, padx=20)
        
        tk.Label(form_frame, text="Название:").grid(row=0, column=0, pady=10, sticky="w")
        name_entry = tk.Entry(form_frame, width=25)
        name_entry.grid(row=0, column=1, pady=10, padx=10)
        
        tk.Label(form_frame, text="Категория:").grid(row=1, column=0, pady=10, sticky="w")
        category_combo = ttk.Combobox(form_frame, width=23, 
                                    values=["Салаты", "Супы", "Горячее", "Пицца", "Напитки", "Десерты"])
        category_combo.grid(row=1, column=1, pady=10, padx=10)
        category_combo.set("Горячее")
        
        tk.Label(form_frame, text="Цена (руб.):").grid(row=2, column=0, pady=10, sticky="w")
        price_var = tk.DoubleVar(value=500.0)
        tk.Spinbox(form_frame, from_=0, to=10000, increment=50, 
                  textvariable=price_var, width=21).grid(row=2, column=1, pady=10, padx=10)
        
        tk.Label(form_frame, text="Описание:").grid(row=3, column=0, pady=10, sticky="nw")
        desc_text = tk.Text(form_frame, height=4, width=25)
        desc_text.grid(row=3, column=1, pady=10, padx=10)
        
        def add_item():
            name = name_entry.get()
            category = category_combo.get()
            price = price_var.get()
            description = desc_text.get("1.0", tk.END).strip()
            
            if not name or not category:
                messagebox.showerror("Ошибка", "Заполните обязательные поля")
                return
            
            try:
                self.db.add_menu_item(name, category, price, description)
                messagebox.showinfo("Успех", "Блюдо добавлено в меню")
                dialog.destroy()
                self.admin_manage_menu()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")
        
        tk.Button(dialog, text="Добавить", command=add_item,
                 bg="#27ae60", fg="white", width=15).pack(pady=20)
    
    def admin_settings(self):
        """Настройки системы"""
        self.clear_window()
        
        tk.Button(self.root, text="← Назад", command=self.show_admin_panel,
                 bg="#7f8c8d", fg="white").pack(anchor=tk.NW, padx=10, pady=10)
        
        tk.Label(self.root, text="Настройки системы", 
                font=("Arial", 18, "bold")).pack(pady=10)
        
        # Получить текущие настройки
        settings = self.db.get_settings()
        
        form_frame = tk.Frame(self.root)
        form_frame.pack(pady=20, padx=50)
        
        # Часы работы
        tk.Label(form_frame, text="Часы работы:").grid(row=0, column=0, pady=10, sticky="w")
        hours_entry = tk.Entry(form_frame, width=30)
        hours_entry.grid(row=0, column=1, pady=10, padx=10)
        hours_entry.insert(0, settings.get('work_hours', '10:00-22:00'))
        
        # Правила бронирования
        tk.Label(form_frame, text="Правила бронирования:").grid(row=1, column=0, pady=10, sticky="w")
        rules_text = tk.Text(form_frame, height=4, width=30)
        rules_text.grid(row=1, column=1, pady=10, padx=10)
        rules_text.insert("1.0", settings.get('booking_rules', ''))
        
        # Размер предоплаты
        tk.Label(form_frame, text="Предоплата (руб.):").grid(row=2, column=0, pady=10, sticky="w")
        prepayment_var = tk.IntVar(value=int(settings.get('prepayment', 300)))
        tk.Spinbox(form_frame, from_=0, to=5000, textvariable=prepayment_var, 
                  width=27).grid(row=2, column=1, pady=10, padx=10)
        
        # Максимальное количество гостей
        tk.Label(form_frame, text="Макс. гостей:").grid(row=3, column=0, pady=10, sticky="w")
        max_guests_var = tk.IntVar(value=int(settings.get('max_guests', 10)))
        tk.Spinbox(form_frame, from_=1, to=50, textvariable=max_guests_var, 
                  width=27).grid(row=3, column=1, pady=10, padx=10)
        
        def save_settings():
            try:
                self.db.update_setting('work_hours', hours_entry.get())
                self.db.update_setting('booking_rules', rules_text.get("1.0", tk.END).strip())
                self.db.update_setting('prepayment', str(prepayment_var.get()))
                self.db.update_setting('max_guests', str(max_guests_var.get()))
                
                messagebox.showinfo("Успех", "Настройки сохранены")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")
        
        tk.Button(self.root, text="Сохранить настройки", command=save_settings,
                 bg="#27ae60", fg="white", width=20, font=("Arial", 11)).pack(pady=20)
    
    def admin_manage_clients(self):
        """Управление базой клиентов"""
        self.clear_window()
        
        tk.Button(self.root, text="← Назад", command=self.show_admin_panel,
                 bg="#7f8c8d", fg="white").pack(anchor=tk.NW, padx=10, pady=10)
        
        tk.Label(self.root, text="База клиентов", 
                font=("Arial", 18, "bold")).pack(pady=10)
        
        clients = self.db.get_all_users()
        
        if not clients:
            tk.Label(self.root, text="Нет клиентов", 
                    font=("Arial", 12)).pack(pady=50)
            return
        
        # Таблица клиентов
        columns = ("ID", "Имя", "Email", "Роль")
        tree = ttk.Treeview(self.root, columns=columns, show="headings", height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150, anchor="center")
        
        for client in clients:
            tree.insert("", tk.END, values=client)
        
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

# ===================== ЗАПУСК ПРИЛОЖЕНИЯ =====================

if __name__ == "__main__":
    print("=" * 50)
    print("ЗАПУСК ПРИЛОЖЕНИЯ 'БРОНИРОВАНИЕ СТОЛИКОВ'")
    print("=" * 50)
    print("\nТестовые пользователи:")
    print("1. Клиент - email: user@mail.ru, пароль: 123")
    print("2. Администратор - email: admin@mail.ru, пароль: 123")
    print("\n" + "=" * 50)
    
    try:
        app = TableBookerApp()
        app.run()
    except Exception as e:
        print(f"\nОШИБКА ПРИ ЗАПУСКЕ: {e}")
        print("Возможные причины:")
        print("1. Нет установленного Python")
        print("2. Нет библиотеки tkinter")
        print("3. Проблемы с правами доступа к файлам")
        input("\nНажмите Enter для выхода...")
