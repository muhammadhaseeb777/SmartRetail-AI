"""Basic functional checks. Run with: python -m unittest test_app.py"""
import unittest
from app import app

class WebsiteTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_pages(self):
        for path in ["/", "/?demo=1", "/analytics", "/about"]:
            self.assertEqual(self.client.get(path).status_code, 200)

    def test_prediction(self):
        response = self.client.post("/", data={
            "product_name": "Gentle Shampoo", "brand": "Example",
            "category": "shampoos", "packaging": "plastic",
            "quantity_value": "250", "quantity_unit": "ml",
            "category_count": "3", "label_count": "1", "country_count": "2",
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Model class scores", response.data)

    def test_missing_input(self):
        response = self.client.post("/", data={})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Please check", response.data)

if __name__ == "__main__":
    unittest.main()
