"""Orders component (SDD section 5.3, business_contracts_en.md).

quote_items was written in WS1.2. Do not rerun the notebook's
%%writefile orders.py cell: it would replace this whole file
"""
from datetime import datetime, timezone

import data_access as data
import reference


def quote_items(restaurant_id, items):
    """Price a cart under the agreed preconditions and guarantees."""
    # DA-03 raises KeyError for an unknown restaurant: our contract turns it into a refusal
    try:
        menu = data.read_menu(restaurant_id)
    except KeyError:
        return {"status": "refused", "reason": "NOT_FOUND",
                "message": f"Restaurant {restaurant_id} not found."}
    dishes = {dish["id"]: dish for dish in menu}

    # Build new line dicts from the current menu, so the result is detached from the cart
    lines = []
    for item in items:
        dish = dishes.get(item["dish_id"])
        if dish is None:
            return {"status": "refused", "reason": "NOT_FOUND",
                    "message": f"Dish {item['dish_id']} is not on this restaurant's menu."}
        if not dish["available"]:
            return {"status": "refused", "reason": "DISH_UNAVAILABLE",
                    "message": f"{dish['name']} is no longer available."}
        lines.append({"dish_id": dish["id"], "name": dish["name"],
                      "quantity": item["quantity"],
                      "unit_price_cents": dish["price_cents"]})

    total_cents = sum(line["quantity"] * line["unit_price_cents"] for line in lines)
    return {"status": "ok", "data": {"items": lines, "total_cents": total_cents}}


# OR-02 and OR-03: order histories (SF-08, SF-09)
# Both return the stored snapshots exactly as they were recorded. They never
# recompute names or amounts, so the customer and restaurant histories always
# show the same values for the same order (SDD decision D3)

def orders_of_user(user_id) -> dict:
    """Orders of one customer, newest first (SF-08.1, SF-08.4).

    Success: {"status": "ok", "data": list of Order}, [] if there are none (SF-08.5).
    Covered refusals: INVALID_REQUEST for an invalid identifier,
    NOT_FOUND for an unknown user. No state change.
    """
    check = reference.check_user(user_id)
    if check["status"] == "refused":
        return check
    # DA-06 returns [] for an unknown user, so the check above is needed for the 404.
    return {"status": "ok", "data": data.list_orders(user_id=user_id)}


def orders_of_restaurant(restaurant_id) -> dict:
    """Orders received by one restaurant, newest first (SF-08.2, SF-08.4).

    Success: {"status": "ok", "data": list of Order}, [] if there are none (SF-08.5).
    Covered refusals: INVALID_REQUEST for an invalid identifier,
    NOT_FOUND for an unknown restaurant. No state change.
    """
    check = reference.check_restaurant(restaurant_id)
    if check["status"] == "refused":
        return check
    return {"status": "ok", "data": data.list_orders(restaurant_id=restaurant_id)}


# OR-01: place an order (SF-05, SF-06, SF-07)

def _is_valid_id(value) -> bool:
    """A valid identifier is an int strictly greater than 0 (SF-05.8)"""
    return type(value) is int and value > 0


def _invalid(message: str) -> dict:
    return {"status": "refused", "reason": "INVALID_REQUEST", "message": message}


def _check_request(request):
    """Step 1 of place_order: shape, types, quantities and duplicates

    Returns (clean_lines, None) when the request is valid, else (None, refusal)
    After this step, the preconditions of quote_items hold
    """
    # SF-05.9:required data present, with conforming types
    if not isinstance(request, dict):
        return None, _invalid("The order must be a JSON object")
    for field in ("user_id", "restaurant_id", "items"):
        if field not in request:
            return None, _invalid(f"{field} is required.")
    # SF-05.8: identifiers are strictly positive integers, not booleans
    if not _is_valid_id(request["user_id"]):
        return None, _invalid("user_id must be a positive integer.")
    if not _is_valid_id(request["restaurant_id"]):
        return None, _invalid("restaurant_id must be a positive integer.")
    items = request["items"]
    if not isinstance(items, list):
        return None, _invalid("items must be a list.")
    # SF-05.1: at least one line
    if not items:
        return None, _invalid("The order must contain at least one line.")

    clean_lines = []
    seen = set()
    for item in items:
        if not isinstance(item, dict) or "dish_id" not in item or "quantity" not in item:
            return None, _invalid("Each line must have dish_id and quantity.")
        dish_id, quantity = item["dish_id"], item["quantity"]
        if not _is_valid_id(dish_id):
            return None, _invalid("dish_id must be a positive integer.")
        # SF-05.2: quantity from 1 to 99, a bool is not a quantity
        if type(quantity) is not int or not 1 <= quantity <= 99:
            return None, _invalid("Quantity must be between 1 and 99.")
        # SF-05.3: the same dish cannot appear in two lines
        if dish_id in seen:
            return None, _invalid(f"Dish {dish_id} appears in more than one line.")
        seen.add(dish_id)
        # Keep only the two expected fields, so quote_items gets exactly its input type
        clean_lines.append({"dish_id": dish_id, "quantity": quantity})
    return clean_lines, None


def place_order(request) -> dict:
    """Check, price and record one order (SDD section 5.3, OR-01)

    `request` is the decoded JSON body and can be any value
    Success: {"status": "ok", "data": {"order_id": int}}; exactly one order is recorded
    Covered refusals: INVALID_REQUEST (shape, types, quantities, duplicates, empty order),
    NOT_FOUND (unknown user, restaurant or dish), DISH_UNAVAILABLE
    On refusal, nothing is recorded and the menus are unchanged (SF-07)
    A total sent by the browser is ignored (SF-06.2)
    """
    # Step 1: shape, types, quantities,duplicates
    lines, refusal = _check_request(request)
    if refusal:
        return refusal

    # Step 2: the customer exists (SF-05.5)
    check = reference.check_user(request["user_id"])
    if check["status"] == "refused":
        return check

    # Step 3: restaurant, dishes, availability and current prices (SF-05.4, SF-05.6,
    # SF-05.7, SF-06.1 to SF-06.4). A refusal is passed on as it is
    quote = quote_items(request["restaurant_id"], lines)
    if quote["status"] == "refused":
        return quote

    # Step 4: snapshot with names and prices copied at submission (SF-06.7, SF-06.8)
    order = {
        "user_id": request["user_id"],
        "restaurant_id": request["restaurant_id"],
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "items": quote["data"]["items"],
        "total_cents": quote["data"]["total_cents"],
    }

    # Step 5: the only write, after every check has passed (SF-06.5, SF-06.6, SF-07.2)
    order_id = data.insert_order(order)
    return {"status": "ok", "data": {"order_id": order_id}}
