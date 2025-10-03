import unittest
import sqlite3
import pandas as pd
from analysis import DataAnalyzer


class TestDataAnalyzer(unittest.TestCase):
    def setUp(self):
        """Создаём временную БД в памяти и наполняем тестовыми данными"""
        self.conn = sqlite3.connect(":memory:")
        cursor = self.conn.cursor()

        # создаём таблицы
        cursor.execute("CREATE TABLE clients (id INTEGER PRIMARY KEY, name TEXT, email TEXT, phone TEXT)")
        cursor.execute("CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price REAL)")
        cursor.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, client_id INTEGER, product_id INTEGER, quantity INTEGER, date TEXT)")

        # добавляем тестовые данные
        cursor.execute("INSERT INTO clients (id, name, email, phone) VALUES (1, 'Иван', 'ivan@example.com', '+79998887766')")
        cursor.execute("INSERT INTO products (id, name, price) VALUES (1, 'Товар', 100.0)")
        cursor.execute("INSERT INTO orders (id, client_id, product_id, quantity, date) VALUES (1, 1, 1, 2, '2023-10-01')")

        self.conn.commit()

        # создаём анализатор, но подкладываем свою БД
        self.analyzer = DataAnalyzer()
        self.analyzer.db.conn = self.conn

    def tearDown(self):
        """Закрываем соединение"""
        self.conn.close()

    def test_load_data(self):
        """Проверяем, что данные загружаются в DataFrame"""
        df = self.analyzer.load_data()
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 1)
        self.assertIn("client_name", df.columns)
        self.assertIn("product_name", df.columns)


if __name__ == "__main__":
    unittest.main()
