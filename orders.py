import data_access as data


def quote_items(restaurant_id, items):
    """Price a cart under the agreed preconditions and guarantees."""
    # DA-03 raises KeyError for an unknown restaurant: our contract turns it into a refusal.
    try:
        menu = data.read_menu(restaurant_id)
    except KeyError:
        return {"status": "refused", "reason": "NOT_FOUND",
                "message": f"Restaurant {restaurant_id} not found."}
    dishes = {dish["id"]: dish for dish in menu}

    # Build new line dicts from the current menu, so the result is detached from the cart.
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
