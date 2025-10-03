"""
analysis.py — модуль для анализа и визуализации данных с ленивыми импортами.

Если пакеты (pandas, matplotlib, seaborn, networkx) не установлены,
методы выбросят ImportError с подсказкой, как установить.
"""

import importlib
from db import DatabaseManager


class MissingDependencyError(ImportError):
    """Специальная ошибка для отсутствующих библиотек."""
    pass


class DataAnalyzer:
    def __init__(self, db_path="shop.db"):
        self.db = DatabaseManager(db_path)
        self._modules = {}

    def _ensure_imports(self, names):
        """
        Подключает модули по именам (например 'pandas', 'matplotlib.pyplot', 'seaborn', 'networkx').
        Если чего-то нет — выбрасывает MissingDependencyError с подсказкой pip.
        """
        missing = set()
        imported = {}
        for name in names:
            if name in self._modules:
                imported[name] = self._modules[name]
                continue
            try:
                m = importlib.import_module(name)
                self._modules[name] = m
                imported[name] = m
            except ImportError:
                # показываем только корневое имя пакета (до первой точки)
                missing.add(name.split(".")[0])
        if missing:
            pkgs = " ".join(sorted(missing))
            raise MissingDependencyError(
                f"Не установлены пакеты: {', '.join(sorted(missing))}.\n"
                f"Установите их командой:\n\n"
                f"python -m pip install {pkgs}\n\n"
                f"(или через PyCharm → Settings → Python Interpreter → Install packages)"
            )
        return imported

    def load_data(self):
        """Загружает таблицу заказов с клиентами и товарами в pandas DataFrame."""
        mods = self._ensure_imports(["pandas"])
        pd = mods["pandas"]
        query = """
        SELECT 
            orders.id AS order_id,
            clients.id AS client_id,
            clients.name AS client_name,
            products.id AS product_id,
            products.name AS product_name,
            products.price AS product_price,
            orders.quantity AS quantity,
            orders.date AS date
        FROM orders
        JOIN clients ON orders.client_id = clients.id
        JOIN products ON orders.product_id = products.id
        """
        df = pd.read_sql_query(query, self.db.conn)
        return df

    def top_clients(self):
        """Столбчатая диаграмма: топ-5 клиентов по числу заказов."""
        mods = self._ensure_imports(["pandas", "matplotlib.pyplot", "seaborn"])
        pd = mods["pandas"]
        plt = mods["matplotlib.pyplot"]
        sns = mods["seaborn"]

        df = self.load_data()
        if df.empty:
            raise ValueError("Нет данных: в базе нет заказов для анализа.")
        top = df.groupby("client_name")["order_id"].count().nlargest(5)
        plt.figure(figsize=(8, 5))
        sns.barplot(x=top.values, y=top.index)
        plt.title("Топ-5 клиентов по количеству заказов")
        plt.xlabel("Количество заказов")
        plt.ylabel("Клиенты")
        plt.tight_layout()
        plt.show(block=True)

    def orders_over_time(self):
        """Линейный график: динамика количества заказов по датам."""
        mods = self._ensure_imports(["pandas", "matplotlib.pyplot"])
        pd = mods["pandas"]
        plt = mods["matplotlib.pyplot"]

        df = self.load_data()
        if df.empty:
            raise ValueError("Нет данных: в базе нет заказов для анализа.")
        # корректно приводим дату и группируем
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.dropna(subset=["date"])
        series = df.groupby(df["date"].dt.date)["order_id"].count().sort_index()
        plt.figure(figsize=(8, 5))
        series.plot(marker="o")
        plt.title("Динамика заказов по датам")
        plt.xlabel("Дата")
        plt.ylabel("Количество заказов")
        plt.grid(True)
        plt.tight_layout()
        plt.show(block=True)

    def client_product_network(self):
        """Граф связей клиентов и товаров (через общие покупки)."""
        mods = self._ensure_imports(["pandas", "matplotlib.pyplot", "networkx"])
        pd = mods["pandas"]
        plt = mods["matplotlib.pyplot"]
        nx = mods["networkx"]

        df = self.load_data()
        if df.empty:
            raise ValueError("Нет данных: в базе нет заказов для анализа.")

        # строим граф
        G = nx.Graph()

        for _, row in df.iterrows():
            client = f"Клиент: {row['client_name']}"
            product = f"Товар: {row['product_name']}"
            G.add_node(client, type="client")
            G.add_node(product, type="product")
            G.add_edge(client, product)

        pos = nx.spring_layout(G, seed=42)
        plt.figure(figsize=(10, 7))
        client_nodes = [n for n, d in G.nodes(data=True) if d["type"] == "client"]
        product_nodes = [n for n, d in G.nodes(data=True) if d["type"] == "product"]

        nx.draw_networkx_nodes(G, pos, nodelist=client_nodes, node_color="lightblue", node_size=800, label="Клиенты")
        nx.draw_networkx_nodes(G, pos, nodelist=product_nodes, node_color="lightgreen", node_size=800, label="Товары")
        nx.draw_networkx_edges(G, pos)
        nx.draw_networkx_labels(G, pos, font_size=9)

        plt.title("Граф связей клиентов и товаров")
        plt.legend(scatterpoints=1)
        plt.axis("off")
        plt.show(block=True)
