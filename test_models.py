import unittest
from models import Client, Product, Order


class TestClient(unittest.TestCase):
    def test_validate_email_valid(self):
        self.assertTrue(Client.validate_email("test@example.com"))
        self.assertTrue(Client.validate_email("user.name@domain.ru"))

    def test_validate_email_invalid(self):
        self.assertFalse(Client.validate_email("invalid"))
        self.assertFalse(Client.validate_email("user@.com"))
        self.assertFalse(Client.validate_email("user@domain"))

    def test_validate_phone_valid(self):
        self.assertTrue(Client.validate_phone("+79998887766"))
        self.assertTrue(Client.validate_phone("89998887766"))

    def test_validate_phone_invalid(self):
        self.assertFalse(Client.validate_phone("12345"))
        self.assertFalse(Client.validate_phone("+712345678"))  # мало цифр
        self.assertFalse(Client.validate_phone("79998887766"))  # без + или 8

    def test_contact_info(self):
        c = Client(id=1, name="Иван", email="ivan@example.com", phone="+79998887766")
        self.assertIn("Иван", c.contact_info())
        self.assertIn("ivan@example.com", c.contact_info())
        self.assertIn("+79998887766", c.contact_info())


class TestOrder(unittest.TestCase):
    def test_total_cost(self):
        product = Product(id=1, name="Товар", price=100.0)
        order = Order(id=1, client=None, product=product, quantity=3)
        self.assertEqual(order.total_cost(), 300.0)

    def test_total_cost_no_product(self):
        order = Order(id=2, client=None, product=None, quantity=5)
        self.assertEqual(order.total_cost(), 0.0)


if __name__ == "__main__":
    unittest.main()
