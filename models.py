"""
models.py — классы данных для системы заказов.
Демонстрируется ООП: наследование, инкапсуляция, полиморфизм.
Также встроена проверка email и телефона через регулярные выражения.
"""

import re
from datetime import datetime


class ValidationError(Exception):
    """Ошибка валидации (например, некорректный email или телефон)."""
    pass


class Entity:
    """Базовый класс для всех сущностей (клиент, товар, заказ)."""

    def __init__(self, entity_id: int, name: str):
        self._id = entity_id
        self._name = name

    @property
    def id(self):
        return self._id

    @property
    def name(self):
        return self._name

    def __str__(self):
        return f"{self.__class__.__name__}(id={self._id}, name={self._name})"


class Client(Entity):
    """Класс клиента (наследует Entity)."""

    EMAIL_REGEX = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    PHONE_REGEX = r"^\+?[0-9]{7,15}$"

    def __init__(self, client_id: int, name: str, email: str, phone: str, address: str):
        super().__init__(client_id, name)
        self._email = None
        self._phone = None
        self._address = address

        # валидация при создании
        self.email = email
        self.phone = phone

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value: str):
        if not re.match(self.EMAIL_REGEX, value):
            raise ValidationError(f"Некорректный email: {value}")
        self._email = value

    @property
    def phone(self):
        return self._phone

    @phone.setter
    def phone(self, value: str):
        if not re.match(self.PHONE_REGEX, value):
            raise ValidationError(f"Некорректный телефон: {value}")
        self._phone = value

    @property
    def address(self):
        return self._address

    def __str__(self):
        return f"Client(id={self.id}, name={self.name}, email={self.email}, phone={self.phone})"


class Product(Entity):
    """Класс товара (наследует Entity)."""

    def __init__(self, product_id: int, name: str, price: float):
        super().__init__(product_id, name)
        self._price = price

    @property
    def price(self):
        return self._price

    def __str__(self):
        return f"Product(id={self.id}, name={self.name}, price={self.price})"


class Order(Entity):
    """Класс заказа (наследует Entity)."""

    def __init__(self, order_id: int, client: Client, product: Product, quantity: int, date=None):
        super().__init__(order_id, f"Order-{order_id}")
        self._client = client
        self._product = product
        self._quantity = quantity
        self._date = date or datetime.now().strftime("%Y-%m-%d")

    @property
    def client(self):
        return self._client

    @property
    def product(self):
        return self._product

    @property
    def quantity(self):
        return self._quantity

    @property
    def date(self):
        return self._date

    def total_price(self):
        """Полная стоимость заказа."""
        return self._product.price * self._quantity

    def __str__(self):
        return (f"Order(id={self.id}, client={self.client.name}, "
                f"product={self.product.name}, qty={self.quantity}, date={self.date}, "
                f"total={self.total_price()})")
