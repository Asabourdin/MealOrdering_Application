"""Orders component (SDD section 5.3, business_contracts_en.md).

quote_items was written in WS1.2. Do not rerun the notebook's
%%writefile orders.py cell: it would replace this whole file
"""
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
