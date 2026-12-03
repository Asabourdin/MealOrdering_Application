# Business layer: Orders interface contract

Version: 1.0 | Status: first service, written in WS1.2 | Provider: `orders.py`
Consumers: the order creation operation of Orders (`place_order`) and, for testing, a route in `app.py`. Binding: synchronous Python calls in the same process.

## 1. Scope and responsibilities

Orders is a business component. It groups the operations that prepare and record orders: pricing a cart, creating an order and reading the order histories. This document starts with one operation, `quote_items`. The other operations are described in the SDD.

`quote_items` prices a cart with the current menu of one restaurant. It checks that the restaurant and the dishes exist and that each dish is available, then copies the current names and prices and computes the total.

`quote_items` does not:

- record an order or change any stored data;
- check the customer (SF-05.5), which is done by the order creation operation;
- check the structure of the cart, the types of the identifiers or the quantities. These checks are left to the caller and are preconditions (section 4.1).

The checks of SF-05 are split between the caller and `quote_items`. No check is removed: together, they reject every case listed in SF-05.

Following CT-05, expected rejections are part of the returned result. `quote_items` never raises the `KeyError` of the data component to its caller.

## 2. Common semantics and types

- Identifiers and quantities are Python `int`, excluding `bool`. Money is a non-negative `int` number of EUR cents.
- Every list and dict returned is new. Changing the result does not change the caller's cart or the stored data.

Input data:

- `CartLine`: `{"dish_id": int, "quantity": int}`. A cart is a `list[CartLine]`.

### Result data

The result follows the CT-05 convention.

- Success: `{"status": "ok", "data": Quote}`.
- Rejection: `{"status": "refused", "reason": str, "message": str}`, with no `data` key.

Where:

- `Quote`: `{"items": list[PricedLine], "total_cents": int}`.
- `PricedLine`: `{"dish_id": int, "name": str, "quantity": int, "unit_price_cents": int}`. It has the same fields as `OrderLine` in the data contract, so the order creation can store it without changes.

## 3. Operation register

| ID | Python signature | Result | State effect | Expected rejections |
|---|---|---|---|---|
| OR-Q1 | `quote_items(restaurant_id: int, items: list[dict]) -> dict` | `Quote` in `data`, one priced line per cart line | None | `NOT_FOUND` (unknown restaurant or dish), `DISH_UNAVAILABLE` |

## 4. Preconditions and postconditions

### 4.1 Preconditions

The caller guarantees, before calling `quote_items`:

- `restaurant_id` is an `int`, not a `bool`, strictly greater than 0 (SF-05.8);
- `items` is a non-empty `list` (SF-05.1);
- each line is a `dict` with the keys `dish_id` and `quantity` (SF-05.9);
- each `dish_id` is an `int`, not a `bool`, strictly greater than 0 (SF-05.8);
- each `quantity` is an `int`, not a `bool`, from 1 to 99 inclusive (SF-05.2);
- no `dish_id` appears in two lines (SF-05.3).

The existence of the restaurant and of the dishes, and their availability, are not preconditions. The caller cannot know them, so `quote_items` checks them.

### 4.2 Success postconditions

When the restaurant exists and every dish exists in its menu and is available:

- the result is `{"status": "ok", "data": {"items": [...], "total_cents": ...}}`;
- `items` has one `PricedLine` per cart line, with the same `dish_id` and `quantity`;
- `name` and `unit_price_cents` are read from the menu when `quote_items` is called. If the restaurant changed a price after the browser loaded the menu, the new price is used (SF-06.1). A price or total sent by the browser is never used (SF-06.2);
- `total_cents` is the sum of `quantity × unit_price_cents` over all lines (SF-06.3), as an `int` in cents (SF-06.4);
- `items` is not modified, and no menu or order is changed. No order is recorded;
- the result is made of new lists and dicts. The caller can change it without any effect on its cart or on the stored data.

### 4.3 Expected rejections

| Reason | When | Requirement |
|---|---|---|
| `NOT_FOUND` | The restaurant does not exist | SF-05.6 |
| `NOT_FOUND` | A `dish_id` is not in this restaurant's menu | SF-05.4 |
| `DISH_UNAVAILABLE` | A requested dish is unavailable when `quote_items` is called | SF-05.7 |

For every rejection:

- the result has `status`, `reason` and a `message` that says which restaurant or dish is the problem. It has no `data` key;
- the whole cart is refused. The caller gets no pricing for the other lines, not even partial data (CT-05, SF-07);
- the cart and the stored data are unchanged.

The reason codes are the same as in section 5 of the HTTP contract, so a route can map `NOT_FOUND` to 404 and `DISH_UNAVAILABLE` to 409 directly.

### 4.4 Sequence diagram

The scenario stops at pricing, before an order is recorded.

```mermaid
sequenceDiagram
    participant A as Calling code
    participant C as Orders (orders.py)
    participant D as Data (data_access.py)

    Note over A: cart already checked (structure, types, quantities, no duplicates)
    A->>C: quote_items(1, items)
    C->>D: read_menu(1)
    D-->>C: current dishes of restaurant 1 (detached copies)

    alt All dishes are available
        Note over C: every dish exists and is available, e.g. 2 x 101 and 1 x 102
        C->>C: copy names and current prices, compute total_cents
        C-->>A: {"status": "ok", "data": {"items": [...], "total_cents": 3150}}
    else A dish is unavailable
        Note over C: dish 103 (Fruit tart) is unavailable
        C-->>A: {"status": "refused", "reason": "DISH_UNAVAILABLE", "message": ...}
    end
```

## 5. Usage example

With the initial prices of restaurant 1 (after `data_access.reset()`): dish 101, Vegetable bowl, 1250 cents, and dish 102, Soup, 650 cents.

```python
import data_access as data
import orders

data.reset()
cart = [{"dish_id": 101, "quantity": 2}, {"dish_id": 102, "quantity": 1}]
result = orders.quote_items(1, cart)
# {"status": "ok", "data": {"items": [
#     {"dish_id": 101, "name": "Vegetable bowl", "quantity": 2, "unit_price_cents": 1250},
#     {"dish_id": 102, "name": "Soup", "quantity": 1, "unit_price_cents": 650}],
#   "total_cents": 3150}}
assert result["data"]["total_cents"] == 2 * 1250 + 1 * 650  # 3150
```

## 6. References

- [Functional specification](functional_specification_en.md): SF-05 (submission checks), SF-06.1 to SF-06.4 (current prices, total in cents), SF-07 (rejection without partial recording).
- [Technical choices](technical_choices_en.md): CT-03 (layers), CT-05 (business results and rejections).
- [Data access contract](data_access_contract_en.md): section 2 (types, detached copies, `OrderLine`), DA-03 (`read_menu` and its `KeyError`).
- [HTTP interface contract](interface_contract_en.md): section 5 (rejection codes and HTTP statuses).
- Workshop 1.2: split of the SF-05 checks between the caller and `quote_items`.
