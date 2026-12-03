# Software design document (SDD)

Project: meal ordering backend reconstruction, loop 1
Baseline documents: requirements and functional specification of 20 November 2026, HTTP interface contract v1.3, data access contract v1.0
Status: working draft

## 1. Purpose and scope

This document describes how we rebuild the backend of the meal ordering application. The functional specification (SF) says what the application must do and the HTTP interface contract (IF) says how the pages talk to it. Here we explain the inside: which business components we create, what each one is responsible for, how they call each other and the contract of each service.

Loop 1 covers menu consultation and updates, order submission and order consultation. Promotions are out of scope (SF-10.1). Two later needs are only designed here and not implemented: restaurant fulfilment (section 8) and persistent storage (section 9).

We keep the three layers given by the starter (CT-03): HTTP in `app.py`, business services in their own modules, and data access through the supplied `data_access.py`.

## 2. Starting point: the previous prototype

The PoC source code is not available, so we separate what is written in the docs folder from what we only suppose.

| Documented in the note | Reported symptom | Our hypothesis about the cause |
|---|---|---|
| Two modules, Client and Restaurant, matching the two pages | Fixing promotions needed changes in several functions | The same rule (prices, totals) was coded in more than one place, once per page |
| Each history prepares the descriptions and amounts of an order separately | Client and Restaurant histories showed different totals for the same order | Each history recomputed amounts from the current menu and its own code, instead of reading one stored value |
| Functions mix HTTP exchanges, checks and data handling | Historical amounts changed after promotions were added | Orders kept references to dishes rather than a copy of names and prices, so a later change in the menu or in the price rule changed old orders |
| Both modules read and write a common store, no direct call between them | | No module owned the menu or the order data, so nobody guaranteed their consistency |

The hypotheses in the third column are ours. The note does not confirm them, but they explain all the symptoms, and our design removes each of them.

What we keep: the pages, the HTTP contract, the idea of a shared store (now the supplied data component behind a contract) and the simple Python call style between parts.

What we change: we split the backend by business responsibility and not by page. Each rule has one owner. An order is priced once, at submission, and stored as a snapshot. Both histories read that same snapshot.

The cost of this change is that we have more modules and we must write the contracts between them (section 5). We think it is worth it, because loop 2 adds a promotion rule and we want it to touch one module only.

## 3. Architecture

### 3.1 Components

| Component | Responsibility | Uses |
|---|---|---|
| `app.py` (HTTP layer) | Reads the HTTP request, checks transport details (content type, JSON parsing, path parameters), calls one business service and turns its result into the HTTP response of the IF contract | All business services |
| `reference.py` | Users and restaurants: lists them and checks that an identifier exists | `data_access` |
| `catalog.py` | Menus: reads a menu for the pages, updates the price and availability of a dish. The only component that changes menus | `data_access` |
| `orders.py` | Prices a cart with the current menu (`quote_items`), validates and records an order, lists the orders of a user or a restaurant | `reference`, `data_access` |
| `data_access.py` (supplied) | Stores users, restaurants, menus and orders in memory | nothing |

Pricing is inside `orders.py`. This grouping comes from WS1.2, where we wrote and implemented `quote_items` as the first service of Orders. We thought about a separate `pricing.py` module, but only the order creation uses pricing, and the pricing rule is one function. Keeping it in Orders puts everything about building an order in one place. In loop 2, the promotion rule goes into `quote_items`, so the change still touches one function. If the promotion rules become large, we can move `quote_items` to its own module without changing its contract.

The supplied `business.menu` operation moves into `catalog.py` with the same contract. The README allows this reorganisation as long as the external contract and the three layers stay the same. `business.py` only keeps a one-line import of `catalog.menu`, because the WS1.2 notebook still imports `business`.

### 3.2 Structure diagram

```mermaid
flowchart TD
    subgraph HTTP layer
        APP[app.py<br/>routes IF-01 to IF-07]
    end
    subgraph Business layer
        REF[reference.py]
        CAT[catalog.py]
        ORD[orders.py<br/>quote_items, place_order, histories]
    end
    subgraph Data access layer
        DA[data_access.py<br/>supplied]
    end

    APP --> REF
    APP --> CAT
    APP --> ORD
    ORD --> REF
    ORD --> DA
    REF --> DA
    CAT --> DA
```

The dependencies only go downwards and there is no cycle. `catalog` does not know that orders exist. `orders` reads the current menu with `data_access.read_menu` (DA-03) but never changes it: only `catalog` writes menus.

### 3.3 Design decisions

D1. An order is priced once. `orders.place_order` calls `quote_items`, which reads the current menu when the submission is processed (SF-06.1) and returns the priced lines and the total. `place_order` stores this result. The total sent by the browser is ignored (SF-06.2).

D2. The stored order is a snapshot. It contains the dish names and unit prices used at submission (SF-06.8). Nothing recomputes it later, so menu changes do not change old orders (SF-09.1).

D3. Both histories return the stored snapshot without changing it. IF-06 and IF-07 use the same code path, so they cannot disagree (SF-08.3, SF-09.2).

D4. Every amount calculation is in `quote_items`. In loop 2 the promotion rule will be added there, and `place_order` and the histories will not change.

D5. All checks happen before the single write. `place_order` only calls `data_access.insert_order` once every rule has passed. A refusal therefore never leaves a partial order (SF-07.2).

D6. Business rules are checked in the services, not in `app.py`. The services can be called directly from Python (as in WS1.2), so they must protect themselves. `app.py` only checks what belongs to HTTP: content type, valid JSON and that path or query parameters are written as plain digits. These HTTP checks and the translation of refusals into HTTP errors are written once, in shared helpers of `app.py` (`read_json_body`, `parse_id`, `refusal_response`, `internal_error`), and every route uses them.

D7. Expected refusals are returned as results, following CT-05. A `KeyError` from `data_access` that the contract lists (unknown restaurant or dish) is turned into a `NOT_FOUND` refusal inside the service. Any other exception is a technical failure and becomes a 500 in `app.py`.

## 4. Shared conventions

Every business service returns one of these two shapes (CT-05):

- success: `{"status": "ok", "data": ...}`
- refusal: `{"status": "refused", "reason": <code>, "message": <text for the user>}`

| Reason code | Meaning | HTTP status set by `app.py` |
|---|---|---|
| `INVALID_REQUEST` | Missing field, wrong type, boolean used as a number, invalid quantity or price, duplicate lines, empty order | 400 |
| `NOT_FOUND` | Unknown user, restaurant or dish | 404 |
| `DISH_UNAVAILABLE` | A requested dish is unavailable | 409 |

A "valid identifier" means a Python `int` strictly greater than 0 whose type is exactly `int`, so `True` is refused (SF-05.8). We check it with `type(x) is int and x > 0`, as in the supplied menu example.

Services never return Flask objects. On refusal, no data is returned and no state changes.

## 5. Internal service contracts

We use the same structure as the data access contract: signature, result, state effect and covered refusals, then preconditions and postconditions.

The full contract of `quote_items` (OR-Q1), started in WS1.2, is in [business_contracts_en.md](business_contracts_en.md) and is part of this SDD. Section 5.3 only sums it up.

### 5.1 `reference.py`

| ID | Signature | Success data | State effect | Covered refusals |
|---|---|---|---|---|
| RF-01 | `list_users() -> dict` | list of User, seed order | None | None |
| RF-02 | `list_restaurants() -> dict` | list of Restaurant, seed order | None | None |
| RF-03 | `check_user(user_id) -> dict` | `None` | None | `INVALID_REQUEST`, `NOT_FOUND` |
| RF-04 | `check_restaurant(restaurant_id) -> dict` | `None` | None | `INVALID_REQUEST`, `NOT_FOUND` |

RF-03 and RF-04 accept any Python value. If it is not a valid identifier the result is `INVALID_REQUEST`. If it is valid but no record has this ID the result is `NOT_FOUND`. They read the lists from DA-01 and DA-02 and never change state.

### 5.2 `catalog.py`

| ID | Signature | Success data | State effect | Covered refusals |
|---|---|---|---|---|
| CA-01 | `menu(restaurant_id) -> dict` | list of Dish, seed order, detached | None | `INVALID_REQUEST`, `NOT_FOUND` |
| CA-02 | `update_dish(restaurant_id, dish_id, update) -> dict` | `None` | Replaces one dish | `INVALID_REQUEST`, `NOT_FOUND` |

CA-01 keeps the supplied `business.menu` contract unchanged.

CA-02, update a dish:
- `update` is the decoded JSON body. It must be a dict with `price_cents`, an `int` (not `bool`) that is 0 or more (SF-03.4), and `available`, a `bool` (SF-03.5). Both fields are required together (SF-03.3).
- The service reads the menu, finds the dish, and builds the full record with the stored name, the new price and the new availability (SF-03.1, SF-03.2). It then calls DA-04.
- Postcondition on success: only this dish changed, the menu order is kept (SF-03.6), and the next CA-01 call shows the new values (SF-03.7).
- Other fields in `update` are ignored, so a request cannot change the dish name (SF-03.2).
- Refusals: invalid identifiers or body give `INVALID_REQUEST` (SF-03.9). Unknown restaurant or dish gives `NOT_FOUND` (SF-03.10). In both cases the menu is unchanged.
- No dish can be created or deleted (SF-03.8).

### 5.3 `orders.py`

| ID | Signature | Success data | State effect | Covered refusals |
|---|---|---|---|---|
| OR-Q1 | `quote_items(restaurant_id, items) -> dict` | `{"items": list[PricedLine], "total_cents": int}` | None | `NOT_FOUND`, `DISH_UNAVAILABLE` |
| OR-01 | `place_order(request) -> dict` | `{"order_id": int}` | Inserts one order | `INVALID_REQUEST`, `NOT_FOUND`, `DISH_UNAVAILABLE` |
| OR-02 | `orders_of_user(user_id) -> dict` | list of Order, newest first | None | `INVALID_REQUEST`, `NOT_FOUND` |
| OR-03 | `orders_of_restaurant(restaurant_id) -> dict` | list of Order, newest first | None | `INVALID_REQUEST`, `NOT_FOUND` |

OR-Q1, price a cart (full contract in [business_contracts_en.md](business_contracts_en.md)):
- The caller guarantees the structure of the cart, the identifier types, quantities from 1 to 99 and no duplicate dish. These are preconditions.
- `quote_items` checks that the restaurant and the dishes exist (`NOT_FOUND`) and that each dish is available (`DISH_UNAVAILABLE`).
- On success, each priced line has the current name and price of the dish, and `total_cents` is the sum of `quantity × unit_price_cents` (SF-06.1 to SF-06.4). Nothing is written.
- In loop 2, the promotion rule changes this function only. Its rounding rule must be specified first (SF-10.2).

OR-01, place an order:
- `request` is the decoded JSON body and can be any value. `place_order` checks it before calling any other service.
- Steps, in this order:
  1. Shape: `request` is a dict with `user_id`, `restaurant_id` and `items`. `items` is a non-empty list of dicts, each with `dish_id` and `quantity` (SF-05.1, SF-05.9). Identifiers are valid (SF-05.8). Each quantity is an `int`, not `bool`, from 1 to 99 (SF-05.2). No `dish_id` appears twice (SF-05.3). Any failure gives `INVALID_REQUEST`. After this step, the preconditions of OR-Q1 hold.
  2. Customer: RF-03 (SF-05.5).
  3. Pricing: OR-Q1 with `restaurant_id` and `items`. It covers the restaurant (SF-05.6), the dishes (SF-05.4), availability (SF-05.7) and current prices (SF-06.1 to SF-06.4). A refusal is returned as it is.
  4. Snapshot: `user_id`, `restaurant_id`, `created_at` (current UTC time as `YYYY-MM-DDTHH:MM:SSZ`, SF-06.7), and `items` and `total_cents` from OR-Q1.
  5. Single write: DA-05, which returns the new ID (SF-06.5, SF-06.6).
- Postcondition on success: exactly one new order exists, and OR-02 and OR-03 both return it with the same values (SF-06.9).
- Postcondition on refusal: no order was inserted, existing orders and menus are unchanged (SF-07.2 to SF-07.4). The message explains the reason (SF-07.1).
- When several reasons apply, the first failing step decides. The SF does not impose an order.
- The total sent by the browser, if any, is ignored.

OR-02 and OR-03, histories:
- They check the identifier with RF-03 or RF-04, then call DA-06 with one filter.
- They return the stored orders as they are, newest first (SF-08.4), and `[]` when there are none (SF-08.5). They never recompute names or amounts (D3).

## 6. Collaboration between business components

`orders` is the only component that uses other business components. These are the contracts it relies on, including the call between two of its own operations:

| Caller | Called service | What the caller relies on |
|---|---|---|
| `orders.place_order` | RF-03 `check_user` | `NOT_FOUND` if the customer does not exist |
| `orders.place_order` | OR-Q1 `quote_items` | Priced lines and total from the current menu, or a `NOT_FOUND` / `DISH_UNAVAILABLE` refusal with no partial data. New dicts that are safe to store. `place_order` must meet its preconditions first (step 1) |
| `orders.orders_of_user` | RF-03 `check_user` | `NOT_FOUND` if the customer does not exist |
| `orders.orders_of_restaurant` | RF-04 `check_restaurant` | `NOT_FOUND` if the restaurant does not exist |

`place_order` passes on refusals from RF-03 and OR-Q1 without changing them, so the HTTP mapping stays the same.

## 7. Order processing

### 7.1 Accepted order

```mermaid
sequenceDiagram
    participant B as Browser
    participant A as app.py
    participant O as orders
    participant R as reference
    participant D as data_access

    B->>A: POST /api/orders (JSON)
    A->>A: check content type and JSON
    A->>O: place_order(request)
    O->>O: check shape, types, quantities, duplicates
    O->>R: check_user(user_id)
    R->>D: list_users()
    R-->>O: ok
    O->>O: quote_items(restaurant_id, items)
    O->>D: read_menu(restaurant_id)
    D-->>O: current dishes (detached copies)
    O->>O: all dishes exist and are available, copy names and prices, compute total_cents
    O->>O: build snapshot with created_at (UTC)
    O->>D: insert_order(snapshot)
    D-->>O: order_id
    O-->>A: ok, {"order_id": id}
    A-->>B: 201 {"order_id": id}
    B->>A: GET /api/orders?user_id=...
    A-->>B: 200, recorded order with backend total
```

### 7.2 Refused order: dish became unavailable

The restaurant made a dish unavailable after the customer loaded the menu.

```mermaid
sequenceDiagram
    participant B as Browser
    participant A as app.py
    participant O as orders
    participant R as reference
    participant D as data_access

    B->>A: POST /api/orders (JSON)
    A->>A: check content type and JSON
    A->>O: place_order(request)
    O->>O: check shape, types, quantities, duplicates
    O->>R: check_user(user_id)
    R->>D: list_users()
    R-->>O: ok
    O->>O: quote_items(restaurant_id, items)
    O->>D: read_menu(restaurant_id)
    D-->>O: current dishes (detached copies)
    O->>O: dish 102 is unavailable, quote_items returns refused DISH_UNAVAILABLE
    O-->>A: refused, DISH_UNAVAILABLE
    Note over O,D: insert_order is never called
    A-->>B: 409 {"error": {"code": "DISH_UNAVAILABLE", ...}}
    B->>B: show message, keep the cart
```

Other refusals follow the same path and stop earlier. An invalid body stops at the first check (400), and an unknown customer stops at `check_user` (404). In every case `insert_order` is not reached.

## 8. Future design: restaurant fulfilment

This section is a design study only (SF-10.5). Nothing here is implemented in loop 1.

### 8.1 Lifecycle

After an order is recorded, the restaurant accepts or refuses it, prepares it and hands it to delivery, and then the delivery is confirmed.

```mermaid
stateDiagram-v2
    [*] --> recorded
    recorded --> accepted: restaurant accepts
    recorded --> refused_by_restaurant: restaurant refuses
    accepted --> preparing: restaurant starts preparation
    preparing --> out_for_delivery: restaurant hands over the order
    out_for_delivery --> delivered: customer confirms delivery
    refused_by_restaurant --> [*]
    delivered --> [*]
```

A refusal by the restaurant is different from the refusal in SF-07. SF-07 happens before recording, so no order exists. Here the order already exists, keeps its ID and its snapshot, and only its status changes.

### 8.2 Ownership

We would add one component, `fulfilment.py`. It owns the status of each order and the allowed transitions. It does not change the snapshot: names, prices and total stay as they were at submission.

| Action | Who does it | Allowed from |
|---|---|---|
| Accept | Restaurant of the order | `recorded` |
| Refuse | Restaurant of the order | `recorded` |
| Start preparation | Restaurant of the order | `accepted` |
| Hand over to delivery | Restaurant of the order | `preparing` |
| Confirm delivery | Customer of the order | `out_for_delivery` |

Each service would return `INVALID_TRANSITION` when the order is not in the right state, `NOT_FOUND` for an unknown order, and `FORBIDDEN` when the wrong restaurant or customer acts. Each change would also store a timestamped event, so both histories can show the same status history.

### 8.3 Impact on the other parts

- `data_access` needs new operations, because DA-05 has no update: for example `read_order(order_id)` and `append_status_event(order_id, event)`.
- The HTTP contract needs new endpoints. Following section 8 of the IF contract, this must be agreed with the frontend owner first.
- `orders.place_order` sets the first status, `recorded`. `catalog`, `quote_items` and the existing histories do not change.
- Without authentication (out of scope), "who does it" cannot really be enforced. A real version would need it.

## 9. Future design: persistent storage

This section is a design study only (SF-10.4).

We would replace `data_access.py` with a version that writes to a database (SQLite is enough at this scale) and keeps the same contract DA-01 to DA-07. Because the business services only depend on this contract, none of them would change.

Points to handle in the new provider:

- Tables: `users`, `restaurants`, `dishes` (primary key `restaurant_id, dish_id`, because dish IDs are local to a restaurant, SF-02.3), `orders` and `order_lines`. Order lines store the name and unit price copied at submission, with no foreign key to the current price.
- `insert_order` writes the order and its lines in one transaction, so a crash cannot leave a partial order.
- Order IDs come from the database and keep increasing across restarts.
- Reads still return new Python dicts, so the "detached" guarantee stays true.
