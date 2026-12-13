"""Unit tests for catalog.py (SDD 5.2, CA-01 and CA-02)"""
import unittest

import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import catalog
import data_access


class MenuTests(unittest.TestCase):
    def setUp(self):
        data_access.reset()

    def test_menu_known_restaurant(self):
        """UT-CA-01: CA-01 returns the dishes of restaurant 1 with id, name, price and availability (SF-02.1)."""
        result = catalog.menu(1)
        self.assertEqual(result["status"], "ok")
        self.assertEqual([d["id"] for d in result["data"]], [101, 102, 103])
        self.assertEqual(result["data"][0], {"id": 101, "name": "Vegetable bowl",
                                             "price_cents": 1250, "available": True})

    def test_menu_refusals(self):
        """UT-CA-02: CA-01 refuses an invalid identifier and an unknown restaurant."""
        self.assertEqual(catalog.menu(True)["reason"], "INVALID_REQUEST")
        self.assertEqual(catalog.menu(-1)["reason"], "INVALID_REQUEST")
        self.assertEqual(catalog.menu(9)["reason"], "NOT_FOUND")

    def test_menu_changes_nothing(self):
        """UT-CA-03: reading a menu does not change any data (SF-02.2)."""
        catalog.menu(1)["data"][0]["price_cents"] = 1
        self.assertEqual(data_access.read_menu(1)[0]["price_cents"], 1250)


class UpdateDishTests(unittest.TestCase):
    def setUp(self):
        data_access.reset()
        self.before = data_access.read_menu(1)

    def assertMenuUnchanged(self):
        self.assertEqual(data_access.read_menu(1), self.before)

    def test_update_changes_only_this_dish(self):
        """UT-CA-04: an accepted update changes only price and availability of one dish (SF-03.1, SF-03.2, SF-03.6, SF-03.7)."""
        result = catalog.update_dish(1, 101, {"price_cents": 1300, "available": False})
        self.assertEqual(result, {"status": "ok", "data": None})
        after = data_access.read_menu(1)
        self.assertEqual(after[0], {"id": 101, "name": "Vegetable bowl",
                                    "price_cents": 1300, "available": False})
        self.assertEqual(after[1:], self.before[1:])

    def test_price_zero_accepted(self):
        """UT-CA-05: a price of 0 cents is accepted (SF-03.4)."""
        self.assertEqual(catalog.update_dish(1, 102, {"price_cents": 0, "available": True})["status"], "ok")

    def test_extra_field_cannot_rename(self):
        """UT-CA-06: an extra "name" field is ignored, the name stays fixed (SF-03.2)."""
        catalog.update_dish(1, 101, {"price_cents": 1300, "available": True, "name": "Other"})
        self.assertEqual(data_access.read_menu(1)[0]["name"], "Vegetable bowl")

    def test_invalid_updates_refused(self):
        """UT-CA-07: invalid identifiers or body give INVALID_REQUEST and change nothing (SF-03.3 to SF-03.5, SF-03.9)."""
        cases = [
            (True, 101, {"price_cents": 1300, "available": True}),
            (1, 0, {"price_cents": 1300, "available": True}),
            (1, 101, [1300, True]),
            (1, 101, {"price_cents": 1300}),
            (1, 101, {"available": True}),
            (1, 101, {"price_cents": -5, "available": True}),
            (1, 101, {"price_cents": True, "available": True}),
            (1, 101, {"price_cents": 12.5, "available": True}),
            (1, 101, {"price_cents": "1300", "available": True}),
            (1, 101, {"price_cents": 1300, "available": "yes"}),
            (1, 101, {"price_cents": 1300, "available": 1}),
        ]
        for args in cases:
            with self.subTest(args=args):
                self.assertEqual(catalog.update_dish(*args)["reason"], "INVALID_REQUEST")
                self.assertMenuUnchanged()

    def test_unknown_references_refused(self):
        """UT-CA-08: unknown restaurant or dish gives NOT_FOUND and changes nothing (SF-03.10, SF-02.3)."""
        body = {"price_cents": 1300, "available": True}
        self.assertEqual(catalog.update_dish(9, 101, body)["reason"], "NOT_FOUND")
        # Dish 201 exists, but in restaurant 2: dish IDs are local to a restaurant.
        self.assertEqual(catalog.update_dish(1, 201, body)["reason"], "NOT_FOUND")
        self.assertMenuUnchanged()


if __name__ == "__main__":
    unittest.main()
