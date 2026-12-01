# Supplier annex — In-memory Data Access Interface Contract

Version: 1.0 | Status: supplied V1 component | Provider: `data_access.py`
Consumers: student-developed business modules. Binding: synchronous Python calls in the same process.

## 1. Scope and responsibilities

This is the contract of a component supplied under the [Supplier technical choices](technical_choices_en.md). The [customer functional specification](functional_specification_en.md) specifies the application behaviour; this technical provider does not implement those business rules.

The component owns preloaded users, restaurants, menus and runtime orders. It reads and writes Python structures in memory. It does not implement HTTP, availability rules, price selection, quantity validation, order totals, timestamps or fulfillment. Students must use this public contract rather than rely on private storage layout.

The layered starter connects menu consultation through `business.menu` to this component; the other routes still return static responses. Students design the remaining business responsibilities and collaborations. This technical API does not decide the internal business decomposition. Its documented Python exceptions remain part of this supplied interface; they are not a convention for business rejections, which belong in business results as described in the project README.

A V2 may replace this provider with persistent storage. Only outline that evolution in the software design document (SDD); do not implement a database or fulfillment.

## 2. Common semantics and data types

- All returned and stored records are deep copies. Editing a returned record does not change storage; an explicit write is required. Editing a submitted record after a write does not change storage either.
- State is shared by callers in one process. It survives requests, but not restart or `reset()`.
- Calls are sequential in this exercise. Concurrent writes, transactions and multi-process consistency are outside the contract.
- IDs are positive Python integers, excluding booleans. Money is a nonnegative integer number of EUR cents; availability is a Python boolean. These are caller preconditions, not validation provided by this component.
- `User` / `Restaurant`: `{"id": int, "name": str}`.
- `Dish`: `{"id": int, "name": str, "price_cents": int, "available": bool}`. Dish IDs are local to a restaurant.
- `OrderInput`: `{"user_id": int, "restaurant_id": int, "created_at": str, "items": list[OrderLine], "total_cents": int}`.
- `OrderLine`: `{"dish_id": int, "name": str, "quantity": int, "unit_price_cents": int}`.
- `Order`: `OrderInput` plus `id: int`. `created_at` follows the HTTP contract's UTC ISO 8601 convention.

The business caller constructs the order snapshot and validates it before insertion. The provider preserves the supplied values without computing or verifying them. Inputs violating documented preconditions have no guaranteed behavior, except for the explicit errors below.

## 3. Operation register

| ID | Python signature | Result | State effect | Explicit errors |
|---|---|---|---|---|
| DA-01 | `list_users() -> list[dict]` | All users, seed order | None | None |
| DA-02 | `list_restaurants() -> list[dict]` | All restaurants, seed order | None | None |
| DA-03 | `read_menu(restaurant_id: int) -> list[dict]` | Restaurant's dishes, seed order | None | `KeyError(restaurant_id)` if unknown |
| DA-04 | `replace_dish(restaurant_id: int, dish: dict) -> None` | `None` | Replace an existing dish in place | `KeyError(restaurant_id)` or `KeyError(dish["id"])` if unknown |
| DA-05 | `insert_order(order: dict) -> int` | Allocated order ID | Append a detached order | None for valid input |
| DA-06 | `list_orders(*, user_id: int \| None = None, restaurant_id: int \| None = None) -> list[dict]` | Matching orders, newest insertion first | None | `ValueError` unless exactly one filter is supplied |
| DA-07 | `reset() -> None` | `None` | Restore seeds, clear orders, restart IDs at 1 | None |

## 4. Preconditions and postconditions

### DA-01 and DA-02 — Reference records
No parameters. Return complete detached records. Reference data cannot be changed through this interface.

### DA-03 — Read a menu
Precondition: a strictly positive integer restaurant ID, excluding booleans. The restaurant’s existence is not a precondition. An unknown restaurant raises `KeyError(restaurant_id)`; a known restaurant returns its menu. No state change occurs, including on error.

### DA-04 — Replace an existing dish
Preconditions: identifier and complete `Dish` record satisfying section 2; preserve the fixed name when replacing a known dish. This is full replacement, not a partial update. The provider does not validate business prices or availability. When restaurant and dish exist, success replaces only that dish, preserving menu order, and returns `None`. An unknown restaurant raises `KeyError(restaurant_id)`; an unknown dish raises `KeyError(dish["id"])`. Both leave state unchanged. Unknown references are explicitly covered error cases, not existence preconditions to check beforehand. No dish can be created or deleted through this interface.

### DA-05 — Insert an order
Precondition: complete, business-validated `OrderInput`, with existing references, nonempty valid lines, a timestamp, a computed total and copied dish names/prices. The provider allocates monotonically increasing IDs starting at 1 after initialization/reset. Any caller-supplied `id` is overwritten. Other values are preserved. A subsequent read through either filter returns the same stored snapshot. Menu edits do not affect recorded orders. No order update or deletion is exposed.

### DA-06 — Query orders
Precondition: exactly one positive integer filter. Unknown user/restaurant IDs return `[]`; reference validation belongs to the business module. Both filters or neither cause `ValueError` without state change. Sorting is reverse insertion order, not timestamp order. All matching orders are returned; no pagination.

### DA-07 — Reset exercise state
No parameters. Restore all seeds and discard all runtime changes. Intended for isolated practice and test setup. Do not expose this operation in the fixed frontend or invoke it on every HTTP request.

## 5. Usage example — contract familiarization

```python
import data_access as data

data.reset()
menu = data.read_menu(1)
dish = menu[0]
dish["price_cents"] = 1300
assert data.read_menu(1)[0]["price_cents"] == 1250  # Detached read.
data.replace_dish(1, dish)
assert data.read_menu(1)[0]["price_cents"] == 1300

# A sample already-validated snapshot for practicing storage calls only.
order_id = data.insert_order({
    "user_id": 1, "restaurant_id": 1,
    "created_at": "2026-10-07T12:00:00Z",
    "items": [{"dish_id": 101, "name": "Vegetable bowl",
               "quantity": 2, "unit_price_cents": 1300}],
    "total_cents": 2600
})
assert data.list_orders(user_id=1)[0]["id"] == order_id
assert data.list_orders(restaurant_id=1)[0]["total_cents"] == 2600
data.reset()
```

## 6. Documentation conventions

This contract uses operation signatures, data definitions, preconditions, postconditions, side effects and explicit errors. Its organization is a simplified application of the SEI interface-documentation guidance (syntax and semantics), not a claim of conformance to a mandatory standard.

Reference: [SEI — Documenting Software Architecture: Documenting Interfaces](https://www.sei.cmu.edu/library/documenting-software-architecture-documenting-interfaces/).

Use the same structure for student-authored internal service contracts. Define the responsibility and guarantees useful to a business consumer rather than mechanically copying a storage operation. No internal component names or service boundaries are imposed.
