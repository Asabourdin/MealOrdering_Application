"""Unit tests for reference.py (SDD 5.1, RF-01 to RF-04). Test IDs: UT-RF-xx."""
import unittest

import sys
from pathlib import Path

# Lets the file also run on its own (python tests/test_x.py or the VS Code Run button):
# the project folder must be on the import path to find app.py and the services.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import data_access
import reference

INVALID_IDS = [True, False, 0, -1, "1", 1.0, None]


class ReferenceTests(unittest.TestCase):
    def setUp(self):
        data_access.reset()

    def test_list_users(self):
        """UT-RF-01: RF-01 returns all users in seed order."""
        result = reference.list_users()
        self.assertEqual(result["status"], "ok")
        self.assertEqual([u["id"] for u in result["data"]], [1, 2, 3])

    def test_list_restaurants(self):
        """UT-RF-02: RF-02 returns all restaurants in seed order."""
        result = reference.list_restaurants()
        self.assertEqual(result["status"], "ok")
        self.assertEqual([r["id"] for r in result["data"]], [1, 2])

    def test_lists_are_detached(self):
        """UT-RF-03: changing a returned list does not change stored data."""
        reference.list_users()["data"][0]["name"] = "Changed"
        self.assertEqual(reference.list_users()["data"][0]["name"], "Alex")

    def test_check_user_known(self):
        """UT-RF-04: RF-03 accepts an existing user."""
        self.assertEqual(reference.check_user(1), {"status": "ok", "data": None})

    def test_check_user_unknown(self):
        """UT-RF-05: RF-03 refuses an unknown user with NOT_FOUND."""
        result = reference.check_user(9)
        self.assertEqual(result["status"], "refused")
        self.assertEqual(result["reason"], "NOT_FOUND")
        self.assertNotIn("data", result)

    def test_check_user_invalid_id(self):
        """UT-RF-06: RF-03 refuses invalid identifiers (bool, 0, negative, str, float, None)."""
        for value in INVALID_IDS:
            with self.subTest(value=value):
                self.assertEqual(reference.check_user(value)["reason"], "INVALID_REQUEST")

    def test_check_restaurant(self):
        """UT-RF-07: RF-04 accepts a known restaurant, refuses unknown and invalid ones."""
        self.assertEqual(reference.check_restaurant(2)["status"], "ok")
        self.assertEqual(reference.check_restaurant(3)["reason"], "NOT_FOUND")
        for value in INVALID_IDS:
            with self.subTest(value=value):
                self.assertEqual(reference.check_restaurant(value)["reason"], "INVALID_REQUEST")


if __name__ == "__main__":
    unittest.main()
