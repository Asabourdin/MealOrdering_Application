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
| Observed | `GET /api/nothing` gives Flask's HTML 404, and `DELETE /api/users` gives an HTML 405. |
| Reproduce | Request any URL under `/api/` that is not in the register, or a listed URL with another method. |
| Resolution | Open. The pages never send these requests, and the contract has no error code for a wrong method. To decide with the team whether to add JSON handlers for 404 and 405 under `/api/`. |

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
| 1 | Identities, restaurants and a menu load, prices and availability show correctly | Checked with Flask's test client. Browser check still to do. |
| 2 | Cart lines change without HTTP calls, switching identity or restaurant clears the cart | Browser only, not checked yet. |
| 3 | A submitted order is found in both histories | Waiting for IF-05 (`place_order`). Histories checked with orders inserted directly through `data_access`: the same order has the same values in both. |
| 4 | A menu update survives rereading | Checked with Flask's test client: after `POST` on IF-04, IF-03 returns the new price and availability, and the name is kept. Browser check still to do. |
| 5 | Totals use current backend prices, snapshots survive menu changes | Snapshot part checked: after a price change in the menu, a recorded order keeps its unit price and total. Pricing at submission waits for IF-05. |
| 6 | Unknown references, unavailable dishes and malformed orders are rejected without partial writes | IF-04 and histories checked (400, 404, menu unchanged after a refusal). Orders wait for IF-05. |
| 7 | The cart is kept after a rejected submission, empty histories and API errors stay usable in the browser | Waiting for IF-05. Empty histories return `[]`. |
