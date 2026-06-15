import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from decimal import Decimal
from db import get_connection


def resource_path(relative_path):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)


class LoginDialog(tk.Toplevel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.title("Вход в систему — ООО «СтройМатериалы»")
        self.geometry("420x250")
        self.resizable(False, False)

        # Центрирование окна
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (420 // 2)
        y = (self.winfo_screenheight() // 2) - (250 // 2)
        self.geometry(f"+{x}+{y}")

        try:
            self.iconbitmap(resource_path("resources/icon.ico"))
        except:
            pass

        # Основной контейнер
        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        title_label = ttk.Label(main_frame, text="ООО «СтройМатериалы»",
                                font=("Calibri", 16, "bold"))
        title_label.pack(pady=(0, 20))

        # Поля ввода
        login_frame = ttk.Frame(main_frame)
        login_frame.pack(fill=tk.X, pady=5)
        ttk.Label(login_frame, text="Логин:", width=10).pack(side=tk.LEFT)
        self.login_edit = ttk.Entry(login_frame)
        self.login_edit.pack(side=tk.LEFT, fill=tk.X, expand=True)

        password_frame = ttk.Frame(main_frame)
        password_frame.pack(fill=tk.X, pady=5)
        ttk.Label(password_frame, text="Пароль:", width=10).pack(side=tk.LEFT)
        self.password_edit = ttk.Entry(password_frame, show="*")
        self.password_edit.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Кнопки
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=20)

        style = ttk.Style()
        style.configure("Accent.TButton", background="#B8860B")

        ttk.Button(button_frame, text="Войти", command=self.try_login,
                   style="Accent.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Войти как гость",
                   command=self.login_as_guest).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Отмена", command=self.destroy).pack(side=tk.LEFT, padx=5)

        self.user_data = None
        self.transient(parent)
        self.grab_set()

        # Нажатие Enter
        self.login_edit.bind("<Return>", lambda e: self.try_login())
        self.password_edit.bind("<Return>", lambda e: self.try_login())

    def try_login(self):
        login = self.login_edit.get().strip()
        password = self.password_edit.get().strip()

        if not login or not password:
            messagebox.showerror("Ошибка", "Введите логин и пароль")
            return

        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor(dictionary=True)
            cur.execute("""
                SELECT u.user_id, u.login, r.name as role_name
                FROM users u
                JOIN roles r ON r.role_id = u.role_id
                WHERE u.login = %s AND u.password = %s
            """, (login, password))
            row = cur.fetchone()
            if row:
                self.user_data = (row["user_id"], row["login"], row["role_name"])
                self.destroy()
            else:
                messagebox.showerror("Ошибка", "Неверный логин или пароль")
        except Exception as e:
            messagebox.showerror("Ошибка БД", str(e))
        finally:
            if cur: cur.close()
            if conn and conn.is_connected(): conn.close()

    def login_as_guest(self):
        self.user_data = (None, "Гость", "гость")
        self.destroy()


class ProductDialog(tk.Toplevel):
    def __init__(self, tovar_id=None, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.tovar_id = tovar_id
        self.title("Товар" if tovar_id else "Новый товар")
        self.geometry("600x550")
        self.resizable(False, False)

        # Центрирование
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (600 // 2)
        y = (self.winfo_screenheight() // 2) - (550 // 2)
        self.geometry(f"+{x}+{y}")

        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Поля ввода
        fields = [
            ("Наименование:", "name_edit", tk.Entry),
            ("Артикул:", "article_edit", tk.Entry),
            ("Цена:", "price_spin", tk.Spinbox),
            ("Скидка %:", "discount_spin", tk.Spinbox),
            ("Количество:", "quantity_spin", tk.Spinbox),
            ("Ед. изм.:", "unit_edit", tk.Entry),
        ]

        self.entries = {}
        for i, (label, attr, widget_type) in enumerate(fields):
            frame = ttk.Frame(main_frame)
            frame.pack(fill=tk.X, pady=5)
            ttk.Label(frame, text=label, width=12).pack(side=tk.LEFT)

            if widget_type == tk.Spinbox:
                widget = ttk.Spinbox(frame, from_=0, to=1000000)
                widget.pack(side=tk.LEFT, fill=tk.X, expand=True)
            else:
                widget = ttk.Entry(frame)
                widget.pack(side=tk.LEFT, fill=tk.X, expand=True)

            setattr(self, attr, widget)
            self.entries[attr] = widget

        # Особые настройки для Spinbox
        self.price_spin.config(from_=0, to=1000000)
        self.discount_spin.config(from_=0, to=100)
        self.quantity_spin.config(from_=0, to=100000)

        # Описание
        desc_frame = ttk.Frame(main_frame)
        desc_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        ttk.Label(desc_frame, text="Описание:", width=12).pack(anchor=tk.NW)
        self.description_edit = tk.Text(desc_frame, height=8, width=50)
        self.description_edit.pack(fill=tk.BOTH, expand=True, padx=(12, 0))

        # Кнопки
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=20)
        ttk.Button(button_frame, text="Сохранить", command=self.save).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Отмена", command=self.destroy).pack(side=tk.LEFT, padx=5)

        self.transient(parent)
        self.grab_set()

        if tovar_id:
            self.load_data()

    def load_data(self):
        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM tovars WHERE tovar_id = %s", (self.tovar_id,))
            row = cur.fetchone()
            if row:
                self.name_edit.delete(0, tk.END)
                self.name_edit.insert(0, row["name"])

                self.article_edit.delete(0, tk.END)
                self.article_edit.insert(0, str(row["article"]) if row["article"] else "")

                self.price_spin.delete(0, tk.END)
                self.price_spin.insert(0, str(int(row["price"])))

                self.discount_spin.delete(0, tk.END)
                self.discount_spin.insert(0, str(row["discount"]))

                self.quantity_spin.delete(0, tk.END)
                self.quantity_spin.insert(0, str(row["quantity"]))

                self.unit_edit.delete(0, tk.END)
                self.unit_edit.insert(0, row["unit"] or "")

                self.description_edit.delete(1.0, tk.END)
                self.description_edit.insert(1.0, row["description"] or "")
        finally:
            if cur: cur.close()
            if conn and conn.is_connected(): conn.close()

    def save(self):
        name = self.name_edit.get().strip()
        if not name:
            messagebox.showerror("Ошибка", "Введите наименование товара")
            return

        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()
            if self.tovar_id is None:
                cur.execute("""
                    INSERT INTO tovars (name, article, price, discount, quantity, unit, description)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (name, self.article_edit.get().strip() or None,
                      int(self.price_spin.get()), int(self.discount_spin.get()),
                      int(self.quantity_spin.get()), self.unit_edit.get().strip(),
                      self.description_edit.get(1.0, tk.END).strip()))
            else:
                cur.execute("""
                    UPDATE tovars SET name=%s, article=%s, price=%s, discount=%s,
                                      quantity=%s, unit=%s, description=%s
                    WHERE tovar_id=%s
                """, (name, self.article_edit.get().strip() or None,
                      int(self.price_spin.get()), int(self.discount_spin.get()),
                      int(self.quantity_spin.get()), self.unit_edit.get().strip(),
                      self.description_edit.get(1.0, tk.END).strip(), self.tovar_id))
            conn.commit()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
        finally:
            if cur: cur.close()
            if conn and conn.is_connected(): conn.close()


class MainWindow(tk.Tk):
    def __init__(self, user_data):
        super().__init__()
        self.user_data = user_data
        self.role = user_data[2].lower() if user_data[2] else "гость"

        self.title("ООО «СтройМатериалы» — Информационная система")
        self.geometry("1200x750")

        try:
            self.iconbitmap(resource_path("resources/icon.ico"))
        except:
            pass

        # Стиль
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Title.TLabel", font=("Calibri", 20, "bold"), foreground="#B8860B")
        style.configure("Header.TLabel", font=("Calibri", 12))
        style.configure("Accent.TButton", background="#B8860B", foreground="white")
        style.map("Accent.TButton", background=[("active", "#9A6F0A")])

        # Основной контейнер
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Шапка
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, padx=10, pady=10)

        # Логотип/заголовок
        logo_label = ttk.Label(header_frame, text="ООО «СтройМатериалы»",
                               font=("Calibri", 22, "bold"), foreground="#B8860B")
        logo_label.pack(side=tk.LEFT)

        # Информация о пользователе
        user_label = ttk.Label(header_frame,
                               text=f"Пользователь: {user_data[1]} | Роль: {user_data[2]}",
                               font=("Calibri", 10))
        user_label.pack(side=tk.RIGHT, padx=10)

        logout_btn = ttk.Button(header_frame, text="Выйти", command=self.logout,
                                style="Accent.TButton")
        logout_btn.pack(side=tk.RIGHT, padx=5)

        # Разделитель
        ttk.Separator(main_frame, orient='horizontal').pack(fill=tk.X, padx=10)

        # Контейнер для контента
        self.content_frame = ttk.Frame(main_frame)
        self.content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.load_interface()

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def load_interface(self):
        self.clear_content()

        if self.role == "гость" or self.role == "клиент":
            self.show_products_guest_or_client()
        elif self.role == "менеджер":
            self.show_manager_interface()
        elif self.role == "администратор":
            self.show_admin_interface()
        else:
            self.show_products_guest_or_client()

    def show_products_guest_or_client(self):
        title = ttk.Label(self.content_frame, text="Каталог товаров (просмотр)",
                          style="Title.TLabel")
        title.pack(pady=(0, 10))

        # Таблица
        columns = ("Наименование", "Артикул", "Цена", "Скидка %", "Остаток", "Ед.")
        self.products_table = ttk.Treeview(self.content_frame, columns=columns, show="headings")

        for col in columns:
            self.products_table.heading(col, text=col)
            self.products_table.column(col, width=150)

        scrollbar = ttk.Scrollbar(self.content_frame, orient=tk.VERTICAL,
                                  command=self.products_table.yview)
        self.products_table.configure(yscrollcommand=scrollbar.set)

        self.products_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.load_products(filtered=False)

    def show_manager_interface(self):
        title = ttk.Label(self.content_frame, text="Товары (менеджер)",
                          style="Title.TLabel")
        title.pack(pady=(0, 10))

        # Поиск
        search_frame = ttk.Frame(self.content_frame)
        search_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(search_frame, text="Поиск:").pack(side=tk.LEFT)
        self.search_edit = ttk.Entry(search_frame)
        self.search_edit.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        self.search_edit.bind("<KeyRelease>", lambda e: self.load_products(filtered=True))

        # Таблица
        columns = ("Наименование", "Артикул", "Цена", "Скидка %", "Остаток", "Ед.")
        self.products_table = ttk.Treeview(self.content_frame, columns=columns, show="headings")

        for col in columns:
            self.products_table.heading(col, text=col)
            self.products_table.column(col, width=150)

        scrollbar = ttk.Scrollbar(self.content_frame, orient=tk.VERTICAL,
                                  command=self.products_table.yview)
        self.products_table.configure(yscrollcommand=scrollbar.set)

        self.products_table.pack(fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.load_products(filtered=True)

        orders_btn = ttk.Button(self.content_frame, text="Просмотреть заказы",
                                command=self.show_orders)
        orders_btn.pack(pady=10)

    def show_admin_interface(self):
        title = ttk.Label(self.content_frame, text="Администрирование — Товары и Заказы",
                          style="Title.TLabel")
        title.pack(pady=(0, 10))

        # Панель инструментов
        toolbar = ttk.Frame(self.content_frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(toolbar, text="Поиск:").pack(side=tk.LEFT)
        self.search_edit = ttk.Entry(toolbar)
        self.search_edit.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        self.search_edit.bind("<KeyRelease>", lambda e: self.load_products(filtered=True, admin_mode=True))

        add_btn = ttk.Button(toolbar, text="Добавить товар", command=self.add_product)
        add_btn.pack(side=tk.RIGHT, padx=5)

        # Таблица товаров
        columns = ("ID", "Наименование", "Цена", "Скидка %", "Остаток", "Редактировать", "Удалить")
        self.products_table = ttk.Treeview(self.content_frame, columns=columns, show="headings", height=15)

        widths = [50, 200, 100, 80, 80, 100, 100]
        for col, width in zip(columns, widths):
            self.products_table.heading(col, text=col)
            self.products_table.column(col, width=width)

        products_scroll = ttk.Scrollbar(self.content_frame, orient=tk.VERTICAL,
                                        command=self.products_table.yview)
        self.products_table.configure(yscrollcommand=products_scroll.set)

        self.products_table.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        products_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.load_products(filtered=True, admin_mode=True)

        # Разделитель
        ttk.Separator(self.content_frame, orient='horizontal').pack(fill=tk.X, pady=10)

        # Заказы
        orders_title = ttk.Label(self.content_frame, text="Заказы",
                                 font=("Calibri", 16, "bold"), foreground="#B8860B")
        orders_title.pack(anchor=tk.W, pady=(10, 5))

        orders_columns = ("ID", "Дата", "Клиент", "Статус", "Сумма")
        self.orders_table = ttk.Treeview(self.content_frame, columns=orders_columns, show="headings", height=8)

        widths = [50, 120, 150, 100, 100]
        for col, width in zip(orders_columns, widths):
            self.orders_table.heading(col, text=col)
            self.orders_table.column(col, width=width)

        orders_scroll = ttk.Scrollbar(self.content_frame, orient=tk.VERTICAL,
                                      command=self.orders_table.yview)
        self.orders_table.configure(yscrollcommand=orders_scroll.set)

        self.orders_table.pack(fill=tk.BOTH, expand=True)
        orders_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.load_orders()

    def load_products(self, filtered=False, admin_mode=False):
        search_text = self.search_edit.get().strip().lower() if filtered and hasattr(self, 'search_edit') else ""

        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM tovars ORDER BY name")
            rows = cur.fetchall()
        finally:
            if cur: cur.close()
            if conn and conn.is_connected(): conn.close()

        # Очистка таблицы
        for item in self.products_table.get_children():
            self.products_table.delete(item)

        for row in rows:
            if search_text and search_text not in row["name"].lower():
                continue

            discount = row["discount"] or 0
            values = []

            if admin_mode:
                values = [
                    row["tovar_id"],
                    row["name"],
                    f"{row['price']:.2f}",
                    str(discount),
                    str(row["quantity"])
                ]

                # Добавляем в таблицу
                item_id = self.products_table.insert("", tk.END, values=values)

                # Подсветка если скидка > 12%
                if discount > 12:
                    self.products_table.tag_configure('high_discount', background='yellow')
                    self.products_table.item(item_id, tags=('high_discount',))

                # Создаем кнопки отдельно (tkinter treeview не поддерживает встраивание виджетов легко)
                # Поэтому добавим их в отдельные колонки через bind
                self.products_table.set(item_id, "Редактировать", "✏️ Ред.")
                self.products_table.set(item_id, "Удалить", "❌ Удал.")

                # Привязываем обработчики
                self.products_table.tag_bind(item_id, '<Button-1>',
                                             lambda e, tid=row["tovar_id"]: self.on_tree_click(e, tid))
            else:
                values = [
                    row["name"],
                    str(row["article"]) if row["article"] else "",
                    f"{row['price']:.2f}",
                    str(discount),
                    str(row["quantity"]),
                    row["unit"] or ""
                ]
                item_id = self.products_table.insert("", tk.END, values=values)

                if discount > 12:
                    self.products_table.tag_configure('high_discount', background='yellow')
                    self.products_table.item(item_id, tags=('high_discount',))

    def on_tree_click(self, event, tovar_id):
        """Обработка клика по кнопкам в админской таблице"""
        region = self.products_table.identify_region(event.x, event.y)
        if region == "cell":
            column = self.products_table.identify_column(event.x)
            if column == "#6":  # Редактировать
                self.edit_product(tovar_id)
            elif column == "#7":  # Удалить
                self.delete_product(tovar_id)

    def add_product(self):
        dlg = ProductDialog(parent=self)
        self.wait_window(dlg)
        self.load_products(filtered=True, admin_mode=True)

    def edit_product(self, tovar_id):
        dlg = ProductDialog(tovar_id=tovar_id, parent=self)
        self.wait_window(dlg)
        self.load_products(filtered=True, admin_mode=True)

    def delete_product(self, tovar_id):
        if messagebox.askyesno("Удаление", "Удалить товар?"):
            conn = None
            cur = None
            try:
                conn = get_connection()
                cur = conn.cursor()
                cur.execute("DELETE FROM tovars WHERE tovar_id = %s", (tovar_id,))
                conn.commit()
                self.load_products(filtered=True, admin_mode=True)
            finally:
                if cur: cur.close()
                if conn and conn.is_connected(): conn.close()

    def load_orders(self):
        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor(dictionary=True)
            cur.execute("""
                SELECT o.order_id, o.order_date, u.full_name as client, o.status, o.total
                FROM orders o
                JOIN users u ON u.user_id = o.user_id
                ORDER BY o.order_date DESC
            """)
            rows = cur.fetchall()
        finally:
            if cur: cur.close()
            if conn and conn.is_connected(): conn.close()

        for item in self.orders_table.get_children():
            self.orders_table.delete(item)

        for row in rows:
            self.orders_table.insert("", tk.END, values=(
                row["order_id"],
                str(row["order_date"]),
                row["client"],
                row["status"],
                f"{row['total']:.2f}"
            ))

    def show_orders(self):
        messagebox.showinfo("Заказы", "Здесь будет подробный просмотр заказов (можно доработать)")

    def logout(self):
        self.destroy()
        show_login()


def show_login():
    login = LoginDialog()
    login.wait_window()
    if login.user_data:
        window = MainWindow(login.user_data)
        window.mainloop()
    else:
        sys.exit(0)


def main():
    show_login()


if __name__ == "__main__":
    main()