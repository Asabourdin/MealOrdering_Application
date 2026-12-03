"""Catalog component: restaurant menus (SDD section 5.2, CA-01 and CA-02)

Catalog is the only component that changes menus. It reads a menu for the
pages and updates the price and availability of an existing dish. It returns
business results (CT-05) and never HTTP responses
"""
import data_access


def _is_valid_id(value) -> bool:
    """A valid identifier is an int (not a bool) strictly greater than 0."""
    return type(value) is int and value > 0


def _refused(reason: str, message: str) -> dict:
    return {"status": "refused", "reason": reason, "message": message}


# CA-01: moved from business.py, same contract.
def menu(restaurant_id: int) -> dict:
    """Return a business result without changing stored data.

    Success: {"status": "ok", "data": detached menu records}.
    Covered refusals: INVALID_REQUEST for an invalid identifier,
    NOT_FOUND for an unknown restaurant. No menu data is returned on refusal.
    """
    if not _is_valid_id(restaurant_id):
        return _refused("INVALID_REQUEST", "restaurant_id must be a positive integer.")
    try:
        dishes = data_access.read_menu(restaurant_id)
    except KeyError:
        return _refused("NOT_FOUND", "Restaurant not found.")
    return {"status": "ok", "data": dishes}


# CA-02: update the price and availability of one existing dish (SF-03).
def update_dish(restaurant_id, dish_id, update) -> dict:
    """Replace the price and availability of a dish, keeping its name.

    `update` is the decoded JSON body: {"price_cents": int >= 0, "available": bool}.
    Success: {"status": "ok", "data": None}; only this dish changes.
    Covered refusals: INVALID_REQUEST for invalid identifiers or body (SF-03.9),
    NOT_FOUND for an unknown restaurant or dish (SF-03.10).
    On refusal, the menu is unchanged.
    """
    if not _is_valid_id(restaurant_id) or not _is_valid_id(dish_id):
        return _refused("INVALID_REQUEST", "Identifiers must be positive integers.")

    # SF-03.3: price and availability are sent together.
    if not isinstance(update, dict) or "price_cents" not in update or "available" not in update:
        return _refused("INVALID_REQUEST", "price_cents and available are both required.")
    price = update["price_cents"]
    available = update["available"]
    # SF-03.4: whole cents, not negative; a bool is not a price.
    if type(price) is not int or price < 0:
        return _refused("INVALID_REQUEST", "price_cents must be a non-negative integer.")
    # SF-03.5: availability is true or false only.
    if type(available) is not bool:
        return _refused("INVALID_REQUEST", "available must be true or false.")

    try:
        dishes = data_access.read_menu(restaurant_id)
    except KeyError:
        return _refused("NOT_FOUND", "Restaurant not found.")
    current = next((dish for dish in dishes if dish["id"] == dish_id), None)
    if current is None:
        return _refused("NOT_FOUND", f"Dish {dish_id} is not on this restaurant's menu.")

    # SF-03.1 and SF-03.2: only price and availability change, the name is kept.
    # DA-04 is a full replacement, so we send the complete record.
    data_access.replace_dish(restaurant_id, {
        "id": dish_id,
        "name": current["name"],
        "price_cents": price,
        "available": available,
    })
    return {"status": "ok", "data": None}
