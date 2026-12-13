# Integration report

Project: meal ordering backend reconstruction, loop 1
Reference: HTTP interface contract v1.3, section 7 (acceptance checklist)

This report records what we checked between the supplied pages and our backend, the differences we found with the HTTP contract, and how we resolved them. An HTTP acknowledgment alone does not count as a result: for every write, we read the data again to check it was really recorded.

## 1. Findings

### INT-01: invalid identifiers in IF-04 and IF-07 returned an HTML page

| | |
|---|---|
| Endpoints | IF-04, IF-07 |
| Expected | An invalid identifier gives a JSON error, `400 INVALID_REQUEST` (contract, section 5). All API responses are JSON (section 2). |
| Observed | With the starter, `GET /api/restaurants/abc/orders` returned Flask's HTML 404 page. The routes used Flask's `<int:...>` converter, which rejects the URL before our code runs. |
| Reproduce | Start the starter app, open `/api/restaurants/abc/orders`. |
| Resolution | Fixed. The routes take the identifier as plain text and convert it in `app.py` (`parse_id`). Now `400 INVALID_REQUEST` in JSON. |

### INT-02: identifier conversion accepted values that are not identifiers

| | |
|---|---|
| Endpoints | IF-03, IF-04, IF-06, IF-07 |
| Expected | Identifiers are positive integers (contract, section 2). Anything else gives 400. |
| Observed | Our first `parse_id` used Python's `int()`, which also accepts `" 1"`, `"+1"`, non-Latin digits such as `"١"`, and `"1_0"`, which it reads as 10. So `/api/restaurants/1_0/menu` gave a 404 for restaurant 10 instead of a 400. |
| Reproduce | `GET /api/restaurants/1_0/menu`, `GET /api/orders?user_id=+1`. |
| Resolution | Fixed. `parse_id` now accepts only ASCII digits. These requests give `400 INVALID_REQUEST`. |

### INT-03: a JSON body equal to `null` was reported as invalid JSON

| | |
|---|---|
| Endpoints | IF-04 (and IF-05, which uses the same helper) |
| Expected | `null` is valid JSON with the wrong shape. A 400 is right, but the message should say what is wrong. |
| Observed | `read_json_body` could not tell `null` from a parsing error, so the message was "The request body is not valid JSON." |
| Reproduce | `POST /api/restaurants/1/menu/101` with body `null` and `Content-Type: application/json`. |
| Resolution | Fixed. Only a parsing error gives "not valid JSON". A valid value of the wrong shape goes to the business service, which answers "price_cents and available are both required." |

### INT-04: unknown API URLs and methods return HTML

| | |
|---|---|
| Endpoints | Outside IF-01 to IF-07 |
| Expected | Section 2 says all API responses are JSON. |
| Observed | `GET /api/nothing` gave Flask's HTML 404, and `DELETE /api/users` gave an HTML 405. The client page reads every API response as JSON, so it would show "The backend returned a non-JSON response". |
| Reproduce | Request any URL under `/api/` that is not in the register, or a listed URL with another method. |
| Resolution | Fixed. Two error handlers in `app.py` answer in the contract's error shape under `/api/` only: an unknown URL gives `404 NOT_FOUND`, and a wrong method gives `405` with the code `INVALID_REQUEST`. The pages outside `/api/` keep Flask's default behaviour. The contract table has no line for status 405, so we reused an existing code instead of creating a new one. The pages never send these requests. |

## 2. Temporary compatibility adjustment

### ADJ-01: server port 5001 instead of 5000

| | |
|---|---|
| Location | Last line of `app.py`: `app.run(host="127.0.0.1", port=5001)` |
| Reason | On macOS, port 5000 is used by the AirPlay Receiver. The browser got a `403` from macOS and showed a blank page, and our app never received the request. The README allows changing this port. |
| Effect | The pages are at `http://127.0.0.1:5001` and `http://127.0.0.1:5001/restaurant`. No change to the pages or to the API paths. |
| Removal condition | Go back to 5000 if the app is run on a machine where port 5000 is free (for example with AirPlay Receiver turned off), or if the grading setup expects 5000. |

## 3. Acceptance checklist

| # | Check (contract, section 7) | Status |
|---|---|---|
| 1 | Identities, restaurants and a menu load, prices and availability show correctly | Passed. Checked with Flask's test client, then in the browser on both pages. |
| 2 | Cart lines change without HTTP calls, switching identity or restaurant clears the cart | Checked in the supplied `client.js`: adding, changing and removing a line only change the `cart` map in the browser and never call `api()`. Changing user or restaurant calls `cart.clear()`. Passed in the browser: no `/api` call appeared in the server log while editing the cart, and switching user or restaurant emptied it. |
| 3 | A submitted order is found in both histories | Checked with Flask's test client: `POST /api/orders` returns `201` with order 1, and IF-06 and IF-07 then return the same order with the same values. Browser check still to do. |
| 4 | A menu update survives rereading | Checked with Flask's test client: after `POST` on IF-04, IF-03 returns the new price and availability, and the name is kept. Passed in the browser: after saving on the restaurant page and pressing Refresh, the new values stayed, and the client page showed them too. |
| 5 | Totals use current backend prices, snapshots survive menu changes | Checked with Flask's test client. A `total_cents` sent in the request is ignored: the stored total is 3150, computed from backend prices. After the soup price changed to 700, a new order used 700, and the earlier order still showed 650 and 3150. Browser check still to do. |
| 6 | Unknown references, unavailable dishes and malformed orders are rejected without partial writes | Checked with Flask's test client on 17 invalid orders: 415 for a non-JSON body, 400 for wrong shape, types, quantities (0, 100, `true`), empty order or duplicate dish, 404 for unknown user, restaurant or dish, 409 for an unavailable dish. After all of them, no order was recorded and the menus were unchanged. Browser check still to do. |
| 7 | The cart is kept after a rejected submission, empty histories and API errors stay usable in the browser | Checked in `client.js`: the cart is cleared only after a successful submission, and an error shows `error.message` from our JSON. Empty histories return `[]`, which the page shows as "No recorded orders.". Browser check of a rejected submission still to do. |
