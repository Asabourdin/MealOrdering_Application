"""Integration tests through the HTTP interface (IF-01 to IF-07). 

They call the Flask application with its test client, exactly as the pages do,
and check status codes, JSON bodies and what is really stored
"""
import contextlib
import io
import unittest
from unittest import mock

import sys
from pathlib import Path

# Lets the file also run on its own (python tests/test_x.py or the VS Code Run button):
# the project folder must be on the import path to find app.py and the services.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import data_access
from app import app


class ApiTestCase(unittest.TestCase):
    def setUp(self):
        data_access.reset()
        self.client = app.test_client()
        # app.py prints every API call; keep the test output readable.
        self._quiet = contextlib.redirect_stdout(io.StringIO())
        self._quiet.__enter__()

    def tearDown(self):
        self._quiet.__exit__(None, None, None)

    def assertError(self, response, status, code):
        """Every API error uses {"error": {"code", "message"}} (contract section 5)."""
        self.assertEqual(response.status_code, status)
        self.assertEqual(response.content_type, "application/json")
        body = response.get_json()
        self.assertEqual(body["error"]["code"], code)
        self.assertTrue(body["error"]["message"])


class ReferenceAndMenuApiTests(ApiTestCase):
    def test_users_and_restaurants(self):
        """IT-01: IF-01 and IF-02 return the preloaded users and restaurants."""
        users = self.client.get("/api/users")
        restaurants = self.client.get("/api/restaurants")
        self.assertEqual(users.status_code, 200)
        self.assertEqual([u["name"] for u in users.get_json()], ["Alex", "Sam", "Taylor"])
        self.assertEqual([r["id"] for r in restaurants.get_json()], [1, 2])

    def test_menu(self):
        """IT-02: IF-03 returns a menu, 400 for an invalid identifier, 404 for an unknown restaurant."""
        response = self.client.get("/api/restaurants/2/menu")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([d["id"] for d in response.get_json()], [201, 202])
        for raw in ["abc", "-1", "0", "1_0", "+1", "1.0"]:
            with self.subTest(raw=raw):
                self.assertError(self.client.get(f"/api/restaurants/{raw}/menu"), 400, "INVALID_REQUEST")
        self.assertError(self.client.get("/api/restaurants/9/menu"), 404, "NOT_FOUND")

    def test_menu_update_survives_rereading(self):
        """IT-03: IF-04 update is visible when the menu is read again (checklist 4)."""
        response = self.client.post("/api/restaurants/1/menu/101",
                                    json={"price_cents": 1300, "available": False})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"ok": True})
        dish = self.client.get("/api/restaurants/1/menu").get_json()[0]
        self.assertEqual(dish, {"id": 101, "name": "Vegetable bowl", "price_cents": 1300, "available": False})

    def test_menu_update_errors(self):
        """IT-04: IF-04 returns 415, 400 and 404 and changes nothing on rejection."""
        url = "/api/restaurants/1/menu/101"
        before = data_access.read_menu(1)
        self.assertError(self.client.post(url, data="price_cents=1"), 415, "UNSUPPORTED_MEDIA_TYPE")
        self.assertError(self.client.post(url, data="{bad", content_type="application/json"), 400, "INVALID_REQUEST")
        self.assertError(self.client.post(url, json={"price_cents": 1300}), 400, "INVALID_REQUEST")
        self.assertError(self.client.post(url, json={"price_cents": True, "available": True}), 400, "INVALID_REQUEST")
        self.assertError(self.client.post("/api/restaurants/abc/menu/101",
                                          json={"price_cents": 1, "available": True}), 400, "INVALID_REQUEST")
        self.assertError(self.client.post("/api/restaurants/1/menu/201",
                                          json={"price_cents": 1, "available": True}), 404, "NOT_FOUND")
        self.assertEqual(data_access.read_menu(1), before)


class OrderApiTests(ApiTestCase):
    ORDER = {"user_id": 1, "restaurant_id": 1,
             "items": [{"dish_id": 101, "quantity": 2}, {"dish_id": 102, "quantity": 1}]}

    def test_order_found_in_both_histories(self):
        """IT-05: IF-05 records the order, IF-06 and IF-07 return the same order (checklist 3)."""
        response = self.client.post("/api/orders", json=self.ORDER)
        self.assertEqual(response.status_code, 201)
        order_id = response.get_json()["order_id"]
        user = self.client.get("/api/orders?user_id=1").get_json()
        restaurant = self.client.get("/api/restaurants/1/orders").get_json()
        self.assertEqual(user[0]["id"], order_id)
        self.assertEqual(user[0], restaurant[0])
        self.assertEqual(user[0]["total_cents"], 3150)

    def test_backend_prices_and_snapshots(self):
        """IT-06: totals use current backend prices and recorded orders survive menu changes (checklist 5)."""
        self.client.post("/api/orders", json={**self.ORDER, "total_cents": 1})
        self.client.post("/api/restaurants/1/menu/102", json={"price_cents": 700, "available": True})
        self.client.post("/api/orders", json={"user_id": 2, "restaurant_id": 1,
                                              "items": [{"dish_id": 102, "quantity": 1}]})
        first = self.client.get("/api/orders?user_id=1").get_json()[0]
        second = self.client.get("/api/orders?user_id=2").get_json()[0]
        self.assertEqual(first["total_cents"], 3150)
        self.assertEqual(first["items"][1]["unit_price_cents"], 650)
        self.assertEqual(second["total_cents"], 700)

    def test_order_rejections_without_write(self):
        """IT-07: IF-05 rejects malformed orders, unknown references and unavailable dishes, with no write (checklist 6)."""
        line = [{"dish_id": 101, "quantity": 1}]
        self.assertError(self.client.post("/api/orders", data="x"), 415, "UNSUPPORTED_MEDIA_TYPE")
        self.assertError(self.client.post("/api/orders", data="{bad", content_type="application/json"),
                         400, "INVALID_REQUEST")
        self.assertError(self.client.post("/api/orders", json={"user_id": 1, "restaurant_id": 1, "items": []}),
                         400, "INVALID_REQUEST")
        self.assertError(self.client.post("/api/orders", json={"user_id": 1, "restaurant_id": 1,
                                                               "items": [{"dish_id": 101, "quantity": 100}]}),
                         400, "INVALID_REQUEST")
        self.assertError(self.client.post("/api/orders", json={"user_id": 9, "restaurant_id": 1, "items": line}),
                         404, "NOT_FOUND")
        self.assertError(self.client.post("/api/orders", json={"user_id": 1, "restaurant_id": 9, "items": line}),
                         404, "NOT_FOUND")
        self.assertError(self.client.post("/api/orders", json={"user_id": 1, "restaurant_id": 1,
                                                               "items": [{"dish_id": 103, "quantity": 1}]}),
                         409, "DISH_UNAVAILABLE")
        self.assertEqual(self.client.get("/api/restaurants/1/orders").get_json(), [])
        self.assertEqual(self.client.get("/api/orders?user_id=1").get_json(), [])

    def test_history_errors(self):
        """IT-08: IF-06 and IF-07 return [] when empty, 400 for missing or invalid IDs, 404 for unknown ones."""
        self.assertEqual(self.client.get("/api/orders?user_id=3").get_json(), [])
        self.assertError(self.client.get("/api/orders"), 400, "INVALID_REQUEST")
        self.assertError(self.client.get("/api/orders?user_id=abc"), 400, "INVALID_REQUEST")
        self.assertError(self.client.get("/api/orders?user_id=9"), 404, "NOT_FOUND")
        self.assertError(self.client.get("/api/restaurants/abc/orders"), 400, "INVALID_REQUEST")
        self.assertError(self.client.get("/api/restaurants/9/orders"), 404, "NOT_FOUND")


class ErrorHandlingApiTests(ApiTestCase):
    def test_unknown_url_and_method(self):
        """IT-09: unknown API URLs and wrong methods answer in JSON (INT-04)."""
        self.assertError(self.client.get("/api/nothing"), 404, "NOT_FOUND")
        self.assertError(self.client.delete("/api/users"), 405, "INVALID_REQUEST")

    def test_unexpected_failure_hides_details(self):
        """IT-10: an unexpected exception gives 500 INTERNAL_ERROR without internal details."""
        with mock.patch("reference.list_users", side_effect=RuntimeError("secret detail")):
            with self.assertLogs(app.logger, level="ERROR"):
                response = self.client.get("/api/users")
        self.assertError(response, 500, "INTERNAL_ERROR")
        self.assertNotIn("secret", response.get_data(as_text=True))

    def test_pages_served(self):
        """IT-11: both pages are served by the application."""
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/restaurant").status_code, 200)


if __name__ == "__main__":
    unittest.main()
