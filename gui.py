import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import re
import csv
import json
from datetime import datetime

# безопасно пробуем подключить анализ
try:
    from analysis import DataAnalyzer
    ANALYSIS_AVAILABLE = True
except ImportError:
    ANALYSIS_AVAILABLE = False
    DataAnalyzer = None


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("CRM система")

        # Подключение к базе
        self.conn = sqlite3.connect("shop.db")
        self.cursor = self.conn.cursor()

        # Создание таблиц
        self.create_tables()

        # Вкладки
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill="both")

        self.setup_clients_tab()
        self.setup_products_tab()
        self.setup_orders_tab()
        self.setup_analysis_tab()
        self.setup_import_export_tab()  # вкладка импорта/экспорта

    def run(self):
        self.root.mainloop()

    def create_tables(self):
        """Создаем таблицы, если их еще нет"""
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS clients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL
            )
        """)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL
            )
        """)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                date TEXT DEFAULT (date('now')),
                FOREIGN KEY(client_id) REFERENCES clients(id),
                FOREIGN KEY(product_id) REFERENCES products(id)
            )
        """)
        self.conn.commit()

    # ----------------------- КЛИЕНТЫ -----------------------
    def setup_clients_tab(self):
        self.clients_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.clients_frame, text="Клиенты")

        self.clients_table = ttk.Treeview(
            self.clients_frame, columns=("id", "name", "email", "phone"), show="headings"
        )
        self.clients_table.heading("id", text="ID")
        self.clients_table.heading("name", text="Имя")
        self.clients_table.heading("email", text="Email")
        self.clients_table.heading("phone", text="Телефон")
        self.clients_table.pack(expand=True, fill="both")

        btn_frame = ttk.Frame(self.clients_frame)
        btn_frame.pack(pady=5)

        ttk.Button(btn_frame, text="Добавить клиента", command=self.add_client_window).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Удалить клиента", command=self.delete_client).pack(side="left", padx=5)

        self.load_clients()

    def load_clients(self):
        for row in self.clients_table.get_children():
            self.clients_table.delete(row)
        self.cursor.execute("SELECT * FROM clients")
        for client in self.cursor.fetchall():
            self.clients_table.insert("", "end", values=client)

    def add_client_window(self):
        window = tk.Toplevel(self.root)
        window.title("Добавить клиента")

        tk.Label(window, text="Имя:").pack()
        name_entry = tk.Entry(window)
        name_entry.pack()

        tk.Label(window, text="Email:").pack()
        email_entry = tk.Entry(window)
        email_entry.pack()

        tk.Label(window, text="Телефон:").pack()
        phone_entry = tk.Entry(window)
        phone_entry.pack()

        def save_client():
            name = name_entry.get().strip()
            email = email_entry.get().strip()
            phone = phone_entry.get().strip()

            if not name:
                messagebox.showerror("Ошибка", "Имя не может быть пустым!")
                return
            if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email):
                messagebox.showerror("Ошибка", "Некорректный email!")
                return
            if not re.match(r"^(\+7\d{10}|8\d{10})$", phone):
                messagebox.showerror("Ошибка", "Телефон должен быть в формате +7XXXXXXXXXX или 8XXXXXXXXXX")
                return

            self.cursor.execute(
                "INSERT INTO clients (name, email, phone) VALUES (?, ?, ?)",
                (name, email, phone),
            )
            self.conn.commit()
            self.load_clients()
            window.destroy()

        ttk.Button(window, text="Сохранить", command=save_client).pack()

    def delete_client(self):
        selected = self.clients_table.selection()
        if not selected:
            messagebox.showerror("Ошибка", "Выберите клиента для удаления!")
            return
        client_id = self.clients_table.item(selected[0])["values"][0]
        self.cursor.execute("DELETE FROM clients WHERE id = ?", (client_id,))
        self.conn.commit()
        self.load_clients()

    # ----------------------- ТОВАРЫ -----------------------
    def setup_products_tab(self):
        self.products_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.products_frame, text="Товары")

        self.products_table = ttk.Treeview(
            self.products_frame, columns=("id", "name", "price"), show="headings"
        )
        self.products_table.heading("id", text="ID")
        self.products_table.heading("name", text="Название")
        self.products_table.heading("price", text="Цена")
        self.products_table.pack(expand=True, fill="both")

        btn_frame = ttk.Frame(self.products_frame)
        btn_frame.pack(pady=5)

        ttk.Button(btn_frame, text="Добавить товар", command=self.add_product_window).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Удалить товар", command=self.delete_product).pack(side="left", padx=5)

        self.load_products()

    def load_products(self):
        for row in self.products_table.get_children():
            self.products_table.delete(row)
        self.cursor.execute("SELECT * FROM products")
        for product in self.cursor.fetchall():
            self.products_table.insert("", "end", values=product)

    def add_product_window(self):
        window = tk.Toplevel(self.root)
        window.title("Добавить товар")

        tk.Label(window, text="Название:").pack()
        name_entry = tk.Entry(window)
        name_entry.pack()

        tk.Label(window, text="Цена:").pack()
        price_entry = tk.Entry(window)
        price_entry.pack()

        def save_product():
            name = name_entry.get().strip()
            try:
                price = float(price_entry.get().strip())
                if price < 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Ошибка", "Цена должна быть положительным числом!")
                return

            self.cursor.execute(
                "INSERT INTO products (name, price) VALUES (?, ?)", (name, price)
            )
            self.conn.commit()
            self.load_products()
            window.destroy()

        ttk.Button(window, text="Сохранить", command=save_product).pack()

    def delete_product(self):
        selected = self.products_table.selection()
        if not selected:
            messagebox.showerror("Ошибка", "Выберите товар для удаления!")
            return
        product_id = self.products_table.item(selected[0])["values"][0]
        self.cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
        self.conn.commit()
        self.load_products()

    # ----------------------- ЗАКАЗЫ -----------------------
    def setup_orders_tab(self):
        self.orders_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.orders_frame, text="Заказы")

        self.orders_table = ttk.Treeview(
            self.orders_frame, columns=("id", "client_name", "product_name", "quantity", "date", "cost"),
            show="headings"
        )
        self.orders_table.heading("id", text="ID")
        self.orders_table.heading("client_name", text="Клиент")
        self.orders_table.heading("product_name", text="Товар")
        self.orders_table.heading("quantity", text="Кол-во")
        self.orders_table.heading("date", text="Дата")
        self.orders_table.heading("cost", text="Стоимость")
        self.orders_table.pack(expand=True, fill="both")

        btn_frame = ttk.Frame(self.orders_frame)
        btn_frame.pack(pady=5)

        ttk.Button(btn_frame, text="Добавить заказ", command=self.add_order_window).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Удалить заказ", command=self.delete_order).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Сортировать по дате", command=self.sort_orders_by_date).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Сортировать по стоимости", command=self.sort_orders_by_cost).pack(side="left", padx=5)

        self.load_orders()

    def load_orders(self):
        for row in self.orders_table.get_children():
            self.orders_table.delete(row)
        self.cursor.execute("""
            SELECT orders.id, clients.name, products.name, orders.quantity, orders.date, (orders.quantity * products.price) AS cost
            FROM orders
            JOIN clients ON orders.client_id = clients.id
            JOIN products ON orders.product_id = products.id
        """)
        for order in self.cursor.fetchall():
            self.orders_table.insert("", "end", values=order)

    def add_order_window(self):
        window = tk.Toplevel(self.root)
        window.title("Добавить заказ")

        # Получаем список клиентов
        self.cursor.execute("SELECT id, name FROM clients")
        clients = self.cursor.fetchall()
        client_dict = {f"{c[0]} - {c[1]}": c[0] for c in clients}

        # Получаем список товаров
        self.cursor.execute("SELECT id, name FROM products")
        products = self.cursor.fetchall()
        product_dict = {f"{p[0]} - {p[1]}": p[0] for p in products}

        tk.Label(window, text="Клиент:").pack()
        client_combo = ttk.Combobox(window, values=list(client_dict.keys()))
        client_combo.pack()

        tk.Label(window, text="Товар:").pack()
        product_combo = ttk.Combobox(window, values=list(product_dict.keys()))
        product_combo.pack()

        tk.Label(window, text="Количество:").pack()
        quantity_entry = tk.Entry(window)
        quantity_entry.pack()

        tk.Label(window, text="Дата (YYYY-MM-DD, пусто = сегодня):").pack()
        date_entry = tk.Entry(window)
        date_entry.pack()

        def save_order():
            client_key = client_combo.get()
            product_key = product_combo.get()
            if client_key not in client_dict or product_key not in product_dict:
                messagebox.showerror("Ошибка", "Выберите клиента и товар!")
                return

            try:
                quantity = int(quantity_entry.get().strip())
                if quantity <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Ошибка", "Количество должно быть числом больше 0!")
                return

            date_str = date_entry.get().strip()
            if not date_str:
                date_str = datetime.now().strftime("%Y-%m-%d")
            else:
                try:
                    datetime.strptime(date_str, "%Y-%m-%d")
                except ValueError:
                    messagebox.showerror("Ошибка", "Дата должна быть в формате YYYY-MM-DD")
                    return

            client_id = client_dict[client_key]
            product_id = product_dict[product_key]

            self.cursor.execute(
                "INSERT INTO orders (client_id, product_id, quantity, date) VALUES (?, ?, ?, ?)",
                (client_id, product_id, quantity, date_str),
            )
            self.conn.commit()
            self.load_orders()
            window.destroy()

        ttk.Button(window, text="Сохранить", command=save_order).pack()

    def delete_order(self):
        selected = self.orders_table.selection()
        if not selected:
            messagebox.showerror("Ошибка", "Выберите заказ для удаления!")
            return
        order_id = self.orders_table.item(selected[0])["values"][0]
        self.cursor.execute("DELETE FROM orders WHERE id = ?", (order_id,))
        self.conn.commit()
        self.load_orders()

    # ----------------------- СОРТИРОВКА -----------------------
    def sort_orders_by_date(self):
        rows = [self.orders_table.item(row)["values"] for row in self.orders_table.get_children()]

        def bubble_sort(arr):
            n = len(arr)
            for i in range(n):
                for j in range(0, n - i - 1):
                    d1 = datetime.strptime(arr[j][4], "%Y-%m-%d")
                    d2 = datetime.strptime(arr[j + 1][4], "%Y-%m-%d")
                    if d1 > d2:
                        arr[j], arr[j + 1] = arr[j + 1], arr[j]
            return arr

        sorted_rows = bubble_sort(rows)

        for row in self.orders_table.get_children():
            self.orders_table.delete(row)
        for row in sorted_rows:
            self.orders_table.insert("", "end", values=row)

    def sort_orders_by_cost(self):
        """Сортировка заказов по стоимости (рекурсивный quick sort)"""
        rows = [self.orders_table.item(row)["values"] for row in self.orders_table.get_children()]

        def quick_sort(arr):
            if len(arr) <= 1:
                return arr
            pivot = arr[0]
            left = [x for x in arr[1:] if float(x[5]) <= float(pivot[5])]
            right = [x for x in arr[1:] if float(x[5]) > float(pivot[5])]
            return quick_sort(left) + [pivot] + quick_sort(right)

        sorted_rows = quick_sort(rows)

        for row in self.orders_table.get_children():
            self.orders_table.delete(row)
        for row in sorted_rows:
            self.orders_table.insert("", "end", values=row)

    # ----------------------- АНАЛИТИКА -----------------------
    def setup_analysis_tab(self):
        self.analysis_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.analysis_frame, text="Аналитика")

        if not ANALYSIS_AVAILABLE:
            tk.Label(self.analysis_frame, text="Библиотеки для анализа не установлены.\n"
                                               "Установите pandas, matplotlib, seaborn, networkx",
                     fg="red").pack(pady=20)
            return

        analyzer = DataAnalyzer("shop.db")

        ttk.Button(self.analysis_frame, text="Топ-5 клиентов",
                   command=lambda: self._safe_run(analyzer.top_clients)).pack(pady=10)
        ttk.Button(self.analysis_frame, text="Динамика заказов",
                   command=lambda: self._safe_run(analyzer.orders_over_time)).pack(pady=10)
        ttk.Button(self.analysis_frame, text="Граф связей",
                   command=lambda: self._safe_run(analyzer.client_product_network)).pack(pady=10)

    def _safe_run(self, func):
        """Безопасный запуск функций анализа с обработкой ошибок"""
        try:
            func()
        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Ошибка анализа", str(e))

    # ----------------------- ИМПОРТ / ЭКСПОРТ -----------------------
    def setup_import_export_tab(self):
        self.ie_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.ie_frame, text="Импорт/Экспорт")

        ttk.Button(self.ie_frame, text="Экспорт клиентов в CSV", command=self.export_clients_csv).pack(pady=5)
        ttk.Button(self.ie_frame, text="Импорт клиентов из CSV", command=self.import_clients_csv).pack(pady=5)

        ttk.Button(self.ie_frame, text="Экспорт товаров в CSV", command=self.export_products_csv).pack(pady=5)
        ttk.Button(self.ie_frame, text="Импорт товаров из CSV", command=self.import_products_csv).pack(pady=5)

        ttk.Button(self.ie_frame, text="Экспорт заказов в JSON", command=self.export_orders_json).pack(pady=5)
        ttk.Button(self.ie_frame, text="Импорт заказов из JSON", command=self.import_orders_json).pack(pady=5)

    def export_clients_csv(self):
        filename = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV файлы", "*.csv")])
        if not filename:
            return
        self.cursor.execute("SELECT id, name, email, phone FROM clients")
        rows = self.cursor.fetchall()
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "name", "email", "phone"])
            writer.writerows(rows)
        messagebox.showinfo("Успех", "Клиенты экспортированы в CSV")

    def import_clients_csv(self):
        filename = filedialog.askopenfilename(filetypes=[("CSV файлы", "*.csv")])
        if not filename:
            return
        with open(filename, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                self.cursor.execute(
                    "INSERT INTO clients (name, email, phone) VALUES (?, ?, ?)",
                    (row["name"], row["email"], row["phone"]),
                )
        self.conn.commit()
        self.load_clients()
        messagebox.showinfo("Успех", "Клиенты импортированы из CSV")

    def export_products_csv(self):
        filename = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV файлы", "*.csv")])
        if not filename:
            return
        self.cursor.execute("SELECT id, name, price FROM products")
        rows = self.cursor.fetchall()
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "name", "price"])
            writer.writerows(rows)
        messagebox.showinfo("Успех", "Товары экспортированы в CSV")

    def import_products_csv(self):
        filename = filedialog.askopenfilename(filetypes=[("CSV файлы", "*.csv")])
        if not filename:
            return
        with open(filename, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                self.cursor.execute(
                    "INSERT INTO products (name, price) VALUES (?, ?)",
                    (row["name"], row["price"]),
                )
        self.conn.commit()
        self.load_products()
        messagebox.showinfo("Успех", "Товары импортированы из CSV")

    def export_orders_json(self):
        filename = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON файлы", "*.json")])
        if not filename:
            return
        self.cursor.execute("""
            SELECT clients.name AS client, products.name AS product, orders.quantity, orders.date
            FROM orders
            JOIN clients ON orders.client_id = clients.id
            JOIN products ON orders.product_id = products.id
        """)
        rows = self.cursor.fetchall()
        data = []
        for row in rows:
            data.append({"client": row[0], "product": row[1], "quantity": row[2], "date": row[3]})
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        messagebox.showinfo("Успех", "Заказы экспортированы в JSON")

    def import_orders_json(self):
        filename = filedialog.askopenfilename(filetypes=[("JSON файлы", "*.json")])
        if not filename:
            return
        with open(filename, encoding="utf-8") as f:
            data = json.load(f)
            for order in data:
                client_name = order["client"]
                product_name = order["product"]
                quantity = order["quantity"]
                date = order["date"]

                # Проверяем клиента
                self.cursor.execute("SELECT id FROM clients WHERE name = ?", (client_name,))
                client_row = self.cursor.fetchone()
                if client_row:
                    client_id = client_row[0]
                else:
                    self.cursor.execute(
                        "INSERT INTO clients (name, email, phone) VALUES (?, ?, ?)",
                        (client_name, "unknown@mail.com", "+70000000000")
                    )
                    self.conn.commit()
                    client_id = self.cursor.lastrowid

                # Проверяем товар
                self.cursor.execute("SELECT id FROM products WHERE name = ?", (product_name,))
                product_row = self.cursor.fetchone()
                if product_row:
                    product_id = product_row[0]
                else:
                    self.cursor.execute(
                        "INSERT INTO products (name, price) VALUES (?, ?)",
                        (product_name, 0.0)
                    )
                    self.conn.commit()
                    product_id = self.cursor.lastrowid

                # Добавляем заказ
                self.cursor.execute(
                    "INSERT INTO orders (client_id, product_id, quantity, date) VALUES (?, ?, ?, ?)",
                    (client_id, product_id, quantity, date)
                )
        self.conn.commit()
        self.load_orders()
        messagebox.showinfo("Успех", "Заказы импортированы из JSON")


if __name__ == "__main__":
    app = App()
    app.run()
