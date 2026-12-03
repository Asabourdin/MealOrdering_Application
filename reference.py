"""Reference component: users and restaurants (SDD section 5.1, RF-01 to RF-04)

Users and restaurants are preloaded and never change. This module lists them
and checks that an identifier exists. It returns business results (CT-05)
and never HTTP responses
"""
import data_access


def _is_valid_id(value) -> bool:
    """A valid identifier is an int (not a bool) strictly greater than 0 (SF-05.8)."""
    return type(value) is int and value > 0


def _check_id(value, records: list[dict], label: str) -> dict:
    """Shared logic of RF-03 and RF-04."""
    if not _is_valid_id(value):
        return {"status": "refused", "reason": "INVALID_REQUEST",
                "message": f"{label}_id must be a positive integer."}
    if not any(record["id"] == value for record in records):
        return {"status": "refused", "reason": "NOT_FOUND",
                "message": f"{label.capitalize()} {value} not found."}
    return {"status": "ok", "data": None}


# RF-01: all users, in seed order (DA-01).
def list_users() -> dict:
    return {"status": "ok", "data": data_access.list_users()}


# RF-02: all restaurants, in seed order (DA-02).
def list_restaurants() -> dict:
    return {"status": "ok", "data": data_access.list_restaurants()}


# RF-03: INVALID_REQUEST for an invalid identifier, NOT_FOUND for an unknown user.
def check_user(user_id) -> dict:
    return _check_id(user_id, data_access.list_users(), "user")


# RF-04: INVALID_REQUEST for an invalid identifier, NOT_FOUND for an unknown restaurant.
def check_restaurant(restaurant_id) -> dict:
    return _check_id(restaurant_id, data_access.list_restaurants(), "restaurant")
