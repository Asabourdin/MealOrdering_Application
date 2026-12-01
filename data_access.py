"""Supplied in-memory component. Public contract: docs/data_access_contract_en.md.

Initial values are hardcoded. Runtime writes are supported; restart clears them.
Business validation belongs to student modules, not to this component.
"""
from copy import deepcopy

_INITIAL = {
    "users": [{"id": 1, "name": "Alex"}, {"id": 2, "name": "Sam"},
              {"id": 3, "name": "Taylor"}],
    "restaurants": [{"id": 1, "name": "Green Kitchen"},
                    {"id": 2, "name": "Corner Cafe"}],
    "menus": {
        1: [{"id": 101, "name": "Vegetable bowl", "price_cents": 1250, "available": True},
            {"id": 102, "name": "Soup", "price_cents": 650, "available": True},
            {"id": 103, "name": "Fruit tart", "price_cents": 450, "available": False}],
        2: [{"id": 201, "name": "Sandwich", "price_cents": 800, "available": True},
            {"id": 202, "name": "Salad", "price_cents": 950, "available": True}]
    },
    "orders": []
}
_state = deepcopy(_INITIAL)
_next_order_id = 1


# DA-01: detached reference records.
def list_users() -> list[dict]:
    return deepcopy(_state["users"])


# DA-02: detached reference records.
def list_restaurants() -> list[dict]:
    return deepcopy(_state["restaurants"])


# DA-03: unknown restaurant raises KeyError(restaurant_id).
def read_menu(restaurant_id: int) -> list[dict]:
    return deepcopy(_state["menus"][restaurant_id])


# DA-04: replace one existing dish; business checks are the caller's job.
def replace_dish(restaurant_id: int, dish: dict) -> None:
    menu = _state["menus"][restaurant_id]
    for index, current in enumerate(menu):
        if current["id"] == dish["id"]:
            menu[index] = deepcopy(dish)
            return
    raise KeyError(dish["id"])


# DA-05: store a caller-built order, allocating only its identifier.
def insert_order(order: dict) -> int:
    global _next_order_id
    stored = deepcopy(order)
    stored["id"] = _next_order_id
    _state["orders"].append(stored)
    _next_order_id += 1
    return stored["id"]


# DA-06: caller selects one filter; no reference-existence check here.
def list_orders(*, user_id: int | None = None,
                restaurant_id: int | None = None) -> list[dict]:
    if (user_id is None) == (restaurant_id is None):
        raise ValueError("Provide exactly one order filter.")
    field, value = ("user_id", user_id) if user_id is not None else ("restaurant_id", restaurant_id)
    return deepcopy([order for order in reversed(_state["orders"])
                     if order[field] == value])


# DA-07: repeatable exercises/tests; not an HTTP operation.
def reset() -> None:
    global _state, _next_order_id
    _state = deepcopy(_INITIAL)
    _next_order_id = 1
