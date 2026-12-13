"""Unit tests for orders.py (SDD 5.3, OR-Q1, OR-01 to OR-03). Test IDs: UT-OR-xx."""
import re
import unittest
from copy import deepcopy

import sys
from pathlib import Path

# Lets the file also run on its own (python tests/test_x.py or the VS Code Run button):
# the project folder must be on the import path to find app.py and the services.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import catalog
import data_access
import orders

CART = [{"dish_id": 101, "quantity": 2}, {"dish_id": 102, "quantity": 1}]
VALID_ORDER = {"user_id": 1, "restaurant_id": 1, "items": CART}


def stored_state():
    """Menus and orders of every restaurant, to check that nothing changed."""
    ids = [r["id"] for r in data_access.list_restaurants()]
    return ([data_access.read_menu(i) for i in ids],
            [data_access.list_orders(restaurant_id=i) for i in ids])


class QuoteItemsTests(unittest.TestCase):
    def setUp(self):
        data_access.reset()

    def test_quote_success(self):
        """UT-OR-01: OR-Q1 prices 2 x 101 and 1 x 102 at 3150 cents with current names and prices (SF-06.1, SF-06.3)."""
        before, cart = stored_state(), deepcopy(CART)
        result = orders.quote_items(1, cart)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["data"]["total_cents"], 3150)
        lines = sorted(result["data"]["items"], key=lambda l: l["dish_id"])
        self.assertEqual(lines, [
            {"dish_id": 101, "name": "Vegetable bowl", "quantity": 2, "unit_price_cents": 1250},
            {"dish_id": 102, "name": "Soup", "quantity": 1, "unit_price_cents": 650},
        ])
        self.assertEqual(cart, CART)
        self.assertEqual(stored_state(), before)

    def test_quote_result_is_detached(self):
        """UT-OR-02: changing the quote does not change the cart or stored data."""
        before, cart = stored_state(), deepcopy(CART)
        result = orders.quote_items(1, cart)
        result["data"]["items"][0]["unit_price_cents"] = 0
        self.assertEqual(cart, CART)
        self.assertEqual(stored_state(), before)

    def test_quote_refusals(self):
        """UT-OR-03: OR-Q1 refuses an unavailable dish, an unknown dish and an unknown restaurant, with no data (SF-05.4, SF-05.6, SF-05.7)."""
        before = stored_state()
        cases = [
            (1, [{"dish_id": 101, "quantity": 1}, {"dish_id": 103, "quantity": 1}], "DISH_UNAVAILABLE"),
            (1, [{"dish_id": 999, "quantity": 1}], "NOT_FOUND"),
            (999, [{"dish_id": 101, "quantity": 1}], "NOT_FOUND"),
        ]
        for restaurant_id, cart, reason in cases:
            with self.subTest(reason=reason, restaurant_id=restaurant_id):
                result = orders.quote_items(restaurant_id, cart)
                self.assertEqual(result["reason"], reason)
                self.assertTrue(result["message"])
                self.assertNotIn("data", result)
        self.assertEqual(stored_state(), before)


class PlaceOrderTests(unittest.TestCase):
    def setUp(self):
        data_access.reset()

    def test_valid_order_recorded_once(self):
        """UT-OR-04: a valid order is recorded once with a snapshot of names and prices (SF-06.5 to SF-06.8)."""
        result = orders.place_order(deepcopy(VALID_ORDER))
        self.assertEqual(result, {"status": "ok", "data": {"order_id": 1}})
        stored = data_access.list_orders(user_id=1)
        self.assertEqual(len(stored), 1)
        order = stored[0]
        self.assertEqual((order["id"], order["user_id"], order["restaurant_id"]), (1, 1, 1))
        self.assertEqual(order["total_cents"], 3150)
        self.assertEqual(order["items"][0]["name"], "Vegetable bowl")
        self.assertRegex(order["created_at"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")

    def test_browser_total_ignored(self):
        """UT-OR-05: a total sent by the browser does not decide the price (SF-06.2)."""
        orders.place_order({**deepcopy(VALID_ORDER), "total_cents": 1})
        self.assertEqual(data_access.list_orders(user_id=1)[0]["total_cents"], 3150)

    def test_invalid_orders_refused_without_write(self):
        """UT-OR-06: malformed orders give INVALID_REQUEST and record nothing (SF-05.1 to SF-05.3, SF-05.8, SF-05.9, SF-07)."""
        line = {"dish_id": 101, "quantity": 1}
        cases = {
            "not an object": [],
            "missing user_id": {"restaurant_id": 1, "items": [line]},
            "missing restaurant_id": {"user_id": 1, "items": [line]},
            "missing items": {"user_id": 1, "restaurant_id": 1},
            "items not a list": {"user_id": 1, "restaurant_id": 1, "items": line},
            "empty order": {"user_id": 1, "restaurant_id": 1, "items": []},
            "user_id bool": {"user_id": True, "restaurant_id": 1, "items": [line]},
            "restaurant_id string": {"user_id": 1, "restaurant_id": "1", "items": [line]},
            "user_id zero": {"user_id": 0, "restaurant_id": 1, "items": [line]},
            "line not an object": {"user_id": 1, "restaurant_id": 1, "items": [101]},
            "line without quantity": {"user_id": 1, "restaurant_id": 1, "items": [{"dish_id": 101}]},
            "dish_id float": {"user_id": 1, "restaurant_id": 1, "items": [{"dish_id": 101.0, "quantity": 1}]},
            "quantity 0": {"user_id": 1, "restaurant_id": 1, "items": [{"dish_id": 101, "quantity": 0}]},
            "quantity 100": {"user_id": 1, "restaurant_id": 1, "items": [{"dish_id": 101, "quantity": 100}]},
            "quantity bool": {"user_id": 1, "restaurant_id": 1, "items": [{"dish_id": 101, "quantity": True}]},
            "quantity string": {"user_id": 1, "restaurant_id": 1, "items": [{"dish_id": 101, "quantity": "2"}]},
            "duplicate dish": {"user_id": 1, "restaurant_id": 1, "items": [line, {"dish_id": 101, "quantity": 2}]},
        }
        before = stored_state()
        for name, request in cases.items():
            with self.subTest(case=name):
                result = orders.place_order(request)
                self.assertEqual(result["reason"], "INVALID_REQUEST")
                self.assertNotIn("data", result)
        self.assertEqual(stored_state(), before)

    def test_quantity_limits_accepted(self):
        """UT-OR-07: quantities 1 and 99 are accepted (SF-05.2)."""
        result = orders.place_order({"user_id": 1, "restaurant_id": 1, "items": [
            {"dish_id": 101, "quantity": 1}, {"dish_id": 102, "quantity": 99}]})
        self.assertEqual(result["status"], "ok")

    def test_unknown_references_refused_without_write(self):
        """UT-OR-08: unknown user, restaurant or dish give NOT_FOUND and record nothing (SF-05.4 to SF-05.6, SF-07)."""
        line = [{"dish_id": 101, "quantity": 1}]
        before = stored_state()
        for request in [{"user_id": 9, "restaurant_id": 1, "items": line},
                        {"user_id": 1, "restaurant_id": 9, "items": line},
                        {"user_id": 1, "restaurant_id": 1, "items": [{"dish_id": 201, "quantity": 1}]}]:
            with self.subTest(request=request):
                self.assertEqual(orders.place_order(request)["reason"], "NOT_FOUND")
        self.assertEqual(stored_state(), before)

    def test_unavailable_dish_refuses_whole_order(self):
        """UT-OR-09: one unavailable dish refuses the whole order, nothing recorded (SF-05.7, SF-07)."""
        before = stored_state()
        result = orders.place_order({"user_id": 1, "restaurant_id": 1, "items": [
            {"dish_id": 101, "quantity": 1}, {"dish_id": 103, "quantity": 1}]})
        self.assertEqual(result["reason"], "DISH_UNAVAILABLE")
        self.assertEqual(stored_state(), before)

    def test_dish_made_unavailable_after_menu_load(self):
        """UT-OR-10: a dish made unavailable after the menu was loaded is refused (SF-05.7)."""
        catalog.update_dish(1, 102, {"price_cents": 650, "available": False})
        result = orders.place_order(deepcopy(VALID_ORDER))
        self.assertEqual(result["reason"], "DISH_UNAVAILABLE")
        self.assertEqual(data_access.list_orders(user_id=1), [])

    def test_current_price_used(self):
        """UT-OR-11: the price at submission applies, even if it changed after the menu was loaded (SF-06.1)."""
        catalog.update_dish(1, 102, {"price_cents": 700, "available": True})
        orders.place_order({"user_id": 2, "restaurant_id": 1, "items": [{"dish_id": 102, "quantity": 1}]})
        self.assertEqual(data_access.list_orders(user_id=2)[0]["total_cents"], 700)

    def test_snapshot_survives_menu_change(self):
        """UT-OR-12: later menu changes do not change a recorded order (SF-09.1)."""
        orders.place_order(deepcopy(VALID_ORDER))
        catalog.update_dish(1, 101, {"price_cents": 9999, "available": False})
        order = data_access.list_orders(user_id=1)[0]
        self.assertEqual(order["items"][0]["unit_price_cents"], 1250)
        self.assertEqual(order["total_cents"], 3150)

    def test_order_ids_increase(self):
        """UT-OR-13: each recorded order receives a new identifier (SF-06.6)."""
        first = orders.place_order(deepcopy(VALID_ORDER))["data"]["order_id"]
        second = orders.place_order(deepcopy(VALID_ORDER))["data"]["order_id"]
        self.assertEqual((first, second), (1, 2))


class HistoryTests(unittest.TestCase):
    def setUp(self):
        data_access.reset()

    def test_empty_histories(self):
        """UT-OR-14: an empty history is an empty list (SF-08.5)."""
        self.assertEqual(orders.orders_of_user(3), {"status": "ok", "data": []})
        self.assertEqual(orders.orders_of_restaurant(2), {"status": "ok", "data": []})

    def test_histories_agree_and_newest_first(self):
        """UT-OR-15: both histories return the same order, newest first (SF-08.1 to SF-08.4)."""
        orders.place_order(deepcopy(VALID_ORDER))
        orders.place_order({"user_id": 2, "restaurant_id": 1, "items": [{"dish_id": 102, "quantity": 1}]})
        orders.place_order({"user_id": 1, "restaurant_id": 2, "items": [{"dish_id": 201, "quantity": 1}]})
        user = orders.orders_of_user(1)["data"]
        restaurant = orders.orders_of_restaurant(1)["data"]
        self.assertEqual([o["id"] for o in user], [3, 1])
        self.assertEqual([o["id"] for o in restaurant], [2, 1])
        self.assertEqual(user[1], restaurant[1])

    def test_histories_agree_after_menu_change(self):
        """UT-OR-16: both histories still agree after a menu change (SF-09.2)."""
        orders.place_order(deepcopy(VALID_ORDER))
        catalog.update_dish(1, 102, {"price_cents": 1, "available": True})
        self.assertEqual(orders.orders_of_user(1)["data"][0], orders.orders_of_restaurant(1)["data"][0])

    def test_history_refusals(self):
        """UT-OR-17: invalid or unknown identifiers are refused."""
        self.assertEqual(orders.orders_of_user(True)["reason"], "INVALID_REQUEST")
        self.assertEqual(orders.orders_of_user(9)["reason"], "NOT_FOUND")
        self.assertEqual(orders.orders_of_restaurant(0)["reason"], "INVALID_REQUEST")
        self.assertEqual(orders.orders_of_restaurant(9)["reason"], "NOT_FOUND")


if __name__ == "__main__":
    unittest.main()
