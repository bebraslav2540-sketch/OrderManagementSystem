"""
db.py — модуль для работы с SQLite, возвращает объекты моделей.

DatabaseManager умеет:
- создавать таблицы (если их нет),
- добавлять/получать/удалять клиентов, товары, заказы,
- возвращать объекты Client/Product/Order (из models.py).
"""

import sqlite3
from typing import List, Optional
from models import Client, Product, Order
from datetime import datetime


class DatabaseManager:
    def __init__(self, db_name: str = "shop.db"):
        """
        Инициализация: создаём подключение и таблицы.
        """
        self.conn = sqlite3.connect(db_name)
        # удобный доступ по имени колонки
        self.conn.row_factory = sqlite3.Row
        self.cur = self.conn.cursor()
        self._create_tables()

    def _create_tables(self):
        """Создаём таблицы clients, products, orders если их нет."""
        self.cur.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            phone TEXT,
            address TEXT
        )
        """)
        self.cur.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            price REAL
        )
        """)
        self.cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            date TEXT,
            FOREIGN KEY(client_id) REFERENCES clients(id),
            FOREIGN KEY(product_id) REFERENCES products(id)
        )
        """)
        self.conn.commit()

    # ---------- Clients ----------
    def add_client(self, client: Client) -> int:
        """Добавить клиента; возвращает id."""
        self.cur.execute(
            "INSERT INTO clients (name, email, phone, address) VALUES (?, ?, ?, ?)",
            (client.name, client.email, client.phone, client.address)
        )
        self.conn.commit()
        client.id = self.cur.lastrowid
        return client.id

    def get_clients(self) -> List[Client]:
        """Вернуть список Client."""
        self.cur.execute("SELECT * FROM clients")
        rows = self.cur.fetchall()
        return [Client(id=row["id"], name=row["name"], email=row["email"], phone=row["phone"], address=row["address"]) for row in rows]

    def get_client(self, client_id: int) -> Optional[Client]:
        """Вернуть Client по id или None."""
        self.cur.execute("SELECT * FROM clients WHERE id = ?", (client_id,))
        row = self.cur.fetchone()
        if not row:
            return None
        return Client(id=row["id"], name=row["name"], email=row["email"], phone=row["phone"], address=row["address"])

    def delete_client(self, client_id: int):
        """Удалить клиента (и связанные заказы НЕ удаляются автоматически)."""
        self.cur.execute("DELETE FROM clients WHERE id = ?", (client_id,))
        self.conn.commit()

    # ---------- Products ----------
    def add_product(self, product: Product) -> int:
        """Добавить товар; вернуть id."""
        self.cur.execute("INSERT INTO products (name, price) VALUES (?, ?)", (product.name, product.price))
        self.conn.commit()
        product.id = self.cur.lastrowid
        return product.id

    def get_products(self) -> List[Product]:
        self.cur.execute("SELECT * FROM products")
        rows = self.cur.fetchall()
        return [Product(id=row["id"], name=row["name"], price=row["price"]) for row in rows]

    def get_product(self, product_id: int) -> Optional[Product]:
        self.cur.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        row = self.cur.fetchone()
        if not row:
            return None
        return Product(id=row["id"], name=row["name"], price=row["price"])

    def delete_product(self, product_id: int):
        self.cur.execute("DELETE FROM products WHERE id = ?", (product_id,))
        self.conn.commit()

    # ---------- Orders ----------
    def add_order(self, order: Order) -> int:
        """Добавить заказ. Ожидается, что order.client и order.product — объекты с id."""
        date_str = order.date or datetime.now().strftime("%Y-%m-%d")
        client_id = order.client.id if getattr(order.client, "id", None) is not None else int(order.client)
        product_id = order.product.id if getattr(order.product, "id", None) is not None else int(order.product)
        self.cur.execute(
            "INSERT INTO orders (client_id, product_id, quantity, date) VALUES (?, ?, ?, ?)",
            (client_id, product_id, order.quantity, date_str)
        )
        self.conn.commit()
        order.id = self.cur.lastrowid
        return order.id

    def get_orders(self) -> List[Order]:
        """Вернуть список Order с вложенными Client и Product."""
        self.cur.execute("""
        SELECT
            orders.id as order_id, orders.quantity as quantity, orders.date as date,
            clients.id as client_id, clients.name as client_name, clients.email as client_email, clients.phone as client_phone, clients.address as client_address,
            products.id as product_id, products.name as product_name, products.price as product_price
        FROM orders
        JOIN clients ON orders.client_id = clients.id
        JOIN products ON orders.product_id = products.id
        ORDER BY orders.date DESC, orders.id DESC
        """)
        rows = self.cur.fetchall()
        result = []
        for r in rows:
            client = Client(id=r["client_id"], name=r["client_name"], email=r["client_email"], phone=r["client_phone"], address=r["client_address"])
            product = Product(id=r["product_id"], name=r["product_name"], price=r["product_price"])
            order = Order(id=r["order_id"], client=client, product=product, quantity=r["quantity"], date=r["date"])
            result.append(order)
        return result

    def delete_order(self, order_id: int):
        self.cur.execute("DELETE FROM orders WHERE id = ?", (order_id,))
        self.conn.commit()
