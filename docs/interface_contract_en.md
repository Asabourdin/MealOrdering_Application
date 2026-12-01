# Supplier annex — HTTP Interface Contract

Version: 1.3 — 2026-10-29
Status: retained external-interface baseline
Consumers: supplied browser application
Provider: student-developed Python backend

## 1. Purpose and boundaries

The [Customer detailed functional specification](functional_specification_en.md) is the reference for expected behaviour and business rules. This annex specifies their external HTTP realisation: operations, fields, response codes and integration observations. The [Supplier choices](technical_choices_en.md) explain the retained framework.

This document defines the externally observable HTTP interface retained for the backend reconstruction. The supplied frontend is fixed. Students identify business responsibilities and choose their internal components and service contracts. No internal business-module decomposition or endpoint ownership is prescribed. Version 1.3 records the PoC reconstruction context and explicitly excludes promotions from the cycle 1 baseline. Requests, responses, error policy and acceptance criteria are unchanged. The teaching skeleton now supplies the HTTP / business / data-access separation and one connected menu example, described in section 6.

Two fixed frontends expose client (`/`, client.html/client.js) and restaurant (`/restaurant`, restaurant.html/restaurant.js) workspaces without authentication. Each page independently selects its restaurant; selections and cart state are not shared. CSS is embedded in each HTML file. Refresh buttons retrieve changes made through the other page; there is no polling. Restaurant actions are deliberately accessible for classroom testing. Menu updates cover prices and availability of existing dishes only; adding or deleting dishes is outside this baseline.

The backend must expose menus, prices and availability, record orders using current menu information, and retrieve orders for users and restaurants. These are behavioral requirements, not internal component names. Promotions, authentication, payment, sessions, delivery, databases and production hosting are outside this cycle 1 baseline. A later cycle 2 evolution will specify the promotion rule and any required contract clarifications before tests are designed. Three selectable users represent identities without authentication. Restaurant and user records are preloaded. Storage in memory is sufficient for the exercise; restarting a completed backend may clear orders and menu changes.

Future restaurant fulfillment (accept/refuse, preparation, delivery and delivery confirmation) is a design-document exercise only. No endpoint or implementation for it is required here.

## 2. Conventions

Base URL: `/api`, on the same origin as the frontend. Reads use GET; mutations use POST. Requests with bodies use `Content-Type: application/json`. All API responses are JSON. Identifiers and quantities are positive integers; monetary values are nonnegative integer EUR cents. Availability is a JSON boolean. Times are UTC ISO 8601 strings, for example `2026-10-07T12:00:00Z`.

The browser holds the cart. Changing user or restaurant clears it. The backend never receives or stores intermediate cart changes. Only order submission sends the cart lines. The browser's displayed total is indicative: the backend computes the authoritative total from current prices.

## 3. Endpoint register

| ID | Method and path | Request | Success response |
|---|---|---|---|
| IF-01 | GET /api/users | None | 200, array of User |
| IF-02 | GET /api/restaurants | None | 200, array of Restaurant |
| IF-03 | GET /api/restaurants/{restaurant_id}/menu | Path ID | 200, array of Dish |
| IF-04 | POST /api/restaurants/{restaurant_id}/menu/{dish_id} | MenuUpdate | 200, `{"ok":true}` |
| IF-05 | POST /api/orders | OrderRequest | 201, `{"order_id":1}` (actual newly allocated ID) |
| IF-06 | GET /api/orders?user_id={user_id} | Required user filter | 200, array of Order |
| IF-07 | GET /api/restaurants/{restaurant_id}/orders | Path ID | 200, array of Order |

IF-06 and IF-07 return newest orders first. An empty result is `[]`, never null. No pagination is required at this scale. The frontend refreshes histories on demand and following an order submission. IF-07 is the restaurant inbox; no separate transmission mechanism is required.

### Internal responsibilities

Within the supplied layered separation, the team determines which business parts provide each behavior and how those parts collaborate. The supplied `business.menu` operation is one example; it does not prescribe the remaining internal components and service signatures. An HTTP endpoint does not have to correspond to a separate business service or component. In particular, a restaurant URL identifies an externally observable resource or reader, not an internal software owner. Specify any required business-service interfaces as part of the design.

### Frontend consumers

| Frontend | Consumed endpoints |
|---|---|
| Client | IF-01, IF-02, IF-03, IF-05, IF-06 |
| Restaurant | IF-02, IF-03, IF-04, IF-07 |

Both pages consume menu and order data. Their boundaries do not prescribe backend decomposition or internal ownership. Page-serving routes and static assets are not counted among the seven API endpoints.

## 4. Data definitions

Required fields are shown below. Responses may contain additional fields, which the frontend ignores. Requests contain only the fields listed.

```json
{"id":1,"name":"Alex"}
```
User and Restaurant share this shape; their ID namespaces are independent.

Dish:
```json
{"id":101,"name":"Vegetable bowl","price_cents":1250,"available":true}
```
Dish IDs need only be unique within a restaurant.

MenuUpdate (full update of these two fields; dish names are fixed):
```json
{"price_cents":1300,"available":false}
```

OrderRequest:
```json
{"user_id":1,"restaurant_id":1,"items":[{"dish_id":101,"quantity":2}]}
```

Order:
```json
{"id":1,"user_id":1,"restaurant_id":1,"created_at":"2026-10-07T12:00:00Z","items":[{"dish_id":101,"name":"Vegetable bowl","quantity":2,"unit_price_cents":1250}],"total_cents":2500}
```
An order stores a snapshot of dish names and prices. Later menu edits must not change historical orders. Total equals the sum of quantity × unit_price_cents. At least one line is required, with no duplicate dish ID. Quantity is between 1 and 99. Orders contain dishes from one restaurant only. All referenced users, restaurants and dishes must exist. Unavailable dishes cause rejection of the entire order; no partial recording. Backend prices at submission apply, including changes since the menu was loaded. The frontend reloads recorded orders to show the authoritative total. An acknowledgment alone does not demonstrate that an order was stored.

## 5. Expected HTTP rejections and unexpected errors

Use this shape for every API error:
```json
{"error":{"code":"INVALID_REQUEST","message":"Quantity must be between 1 and 99."}}
```

| HTTP status | Code | Meaning |
|---|---|---|
| 400 | INVALID_REQUEST | Invalid JSON, missing fields, incorrect types, invalid quantity, duplicate lines or empty order |
| 404 | NOT_FOUND | Unknown user, restaurant or dish |
| 409 | DISH_UNAVAILABLE | A requested dish is unavailable |
| 415 | UNSUPPORTED_MEDIA_TYPE | A mutation body is not sent as application/json |
| 500 | INTERNAL_ERROR | Unexpected server error; do not expose internal details |

No mutation occurs on rejection. A dish becoming unavailable between menu loading and order submission is an expected business rejection: reject the entire order with 409, not 500. Business services return explicit success/rejection results according to the project README; the HTTP layer maps them to this unchanged wire format. The `error` key in an HTTP response does not prescribe a Python exception. Unexpected technical failures remain separate and use 500. The browser displays the provided error message and preserves the cart after a failed submission. JSON booleans are not valid integer IDs, prices or quantities, even though Python treats bool as a subclass of int.

## 6. Starter behavior versus implementation target

The PoC source is not supplied for this design activity. Agathe has requested a reconstruction after regressions appeared when promotions were added. The delivered app.py is a new layered starter prepared for that reconstruction; it is not the previous PoC. It logs API calls and supplies one connected path: IF-03 calls `business.menu`, which uses `data_access.read_menu`. This read operation checks the restaurant identifier, returns detached menu data and changes no state. The HTTP route translates invalid identifiers and unknown restaurants into the specified JSON errors. The other API routes still return static responses and remain to be connected to the business operations designed by the team. The working in-memory provider is supplied in `data_access.py`; its public Python contract is in `data_access_contract_en.md`.

The menu example implements IF-03. The other success responses conform to the shapes above, but their behavior is deliberately incomplete:

- IF-01 and IF-02 return fixed selectable records.
- IF-03 returns each existing restaurant’s menu through the supplied layers; an invalid identifier returns 400 and an unknown restaurant returns 404. A direct call to `business.menu(restaurant_id)` returns `{"status": "ok", "data": [...]}` with detached menu records, or `{"status": "refused", "reason": ..., "message": ...}` with `INVALID_REQUEST` for an invalid identifier or `NOT_FOUND` for an unknown restaurant. Neither outcome changes state. It never returns an HTTP response. The route unwraps successful data or maps a rejection to the existing HTTP response.
- IF-04 acknowledges any update but rereading the menu shows unchanged values.
- IF-05 always acknowledges order ID 1; it does not create an order.
- IF-06 and IF-07 always return empty arrays.

Consequently, valid empty histories after an acknowledgment are expected with the starter. Students implement the remaining business behavior and connect it to the routes; the external interface stays stable. The error policy in section 5 remains to be implemented for the other routes. The first example can be reorganized as part of a justified design, while preserving its external contract and the HTTP / business / data-access separation.

## 7. Integration acceptance checklist

1. Load identities and restaurants, then a menu; prices and availability render correctly.
2. Add, change and remove cart lines without HTTP calls; switching identity or restaurant clears the cart.
3. Submit an order and retrieve the same recorded order through both history endpoints.
4. Update a menu price/availability and verify it survives rereading during the running process.
5. Verify order totals use current backend prices and historical snapshots survive later menu changes.
6. Reject unknown references, unavailable dishes and malformed orders without partial writes.
7. Preserve the cart on rejected submission; empty histories and API errors remain usable in the browser.

Record integration findings in an integration report: endpoint ID, expected behavior, observed behavior, reproduction steps and resolution. Record interface deviations explicitly; if a temporary compatibility adjustment is necessary, document its location, rationale and removal condition. No intentional interface defect is included in this release.

## 8. Change control

This version is the shared integration baseline. Proposed changes to externally visible fields, URLs or meanings require updating this document and agreeing changes with the frontend owner before implementation. Internal module interfaces belong in the software design document (SDD). The guided case in WS1.2 starts this work without prescribing the remaining components or their contracts. The frontend may not be modified as a shortcut to bypass this contract.
