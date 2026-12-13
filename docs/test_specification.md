# Test specification and results

Project: meal ordering backend reconstruction, loop 1
Run on: 13 December 2026, macOS, Python 3.13.3, Flask 3.1.3

## 1. Scope and approach

We test the backend at two levels

- Unit tests call the business services directly in Python: `reference`, `catalog` and `orders` (SDD section 5). They check results, refusal reasons and what is stored

- Integration tests call the Flask application through its test client, with the same URLs, methods and JSON bodies as the supplied pages (IF-01 to IF-07). They check HTTP status codes, the JSON error format of the contract and what is really recorded, not only the acknowledgment

On top of these automated tests, we ran the acceptance checklist of the HTTP contract (section 7) by hand in the browser. Its results are in the integration report.

The tests use `unittest`, which comes with Python, so nothing more needs to be installed. Every test starts with `data_access.reset()`, so tests do not depend on each other and can run in any order or alone.

To check that a refusal records nothing, the tests compare all menus and orders before and after the call. When a test case groups several inputs, each input runs as a separate `subTest`, so a failure names the input that failed.

## 2. How to run

From the project folder:

- whole suite: `.venv/bin/python -m unittest -v`
- one file: `.venv/bin/python -m unittest tests.test_orders`
- one test: `.venv/bin/python -m unittest tests.test_orders.PlaceOrderTests.test_current_price_used`

More details are in `HOW_TO_RUN.md`.

## 3. Unit test cases

### 3.1 `reference.py` (`tests/test_reference.py`)

| ID | What is checked (requirement) | Test | Result |
|---|---|---|---|
| UT-RF-01 | RF-01 returns all users in seed order. | `test_reference.ReferenceTests.test_list_users` | Pass |
| UT-RF-02 | RF-02 returns all restaurants in seed order. | `test_reference.ReferenceTests.test_list_restaurants` | Pass |
| UT-RF-03 | Changing a returned list does not change stored data. | `test_reference.ReferenceTests.test_lists_are_detached` | Pass |
| UT-RF-04 | RF-03 accepts an existing user. | `test_reference.ReferenceTests.test_check_user_known` | Pass |
| UT-RF-05 | RF-03 refuses an unknown user with NOT_FOUND. | `test_reference.ReferenceTests.test_check_user_unknown` | Pass |
| UT-RF-06 | RF-03 refuses invalid identifiers (bool, 0, negative, str, float, None). | `test_reference.ReferenceTests.test_check_user_invalid_id` | Pass |
| UT-RF-07 | RF-04 accepts a known restaurant, refuses unknown and invalid ones. | `test_reference.ReferenceTests.test_check_restaurant` | Pass |

### 3.2 `catalog.py` (`tests/test_catalog.py`)

| ID | What is checked (requirement) | Test | Result |
|---|---|---|---|
| UT-CA-01 | CA-01 returns the dishes of restaurant 1 with id, name, price and availability (SF-02.1). | `test_catalog.MenuTests.test_menu_known_restaurant` | Pass |
| UT-CA-02 | CA-01 refuses an invalid identifier and an unknown restaurant. | `test_catalog.MenuTests.test_menu_refusals` | Pass |
| UT-CA-03 | Reading a menu does not change any data (SF-02.2). | `test_catalog.MenuTests.test_menu_changes_nothing` | Pass |
| UT-CA-04 | An accepted update changes only price and availability of one dish (SF-03.1, SF-03.2, SF-03.6, SF-03.7). | `test_catalog.UpdateDishTests.test_update_changes_only_this_dish` | Pass |
| UT-CA-05 | A price of 0 cents is accepted (SF-03.4). | `test_catalog.UpdateDishTests.test_price_zero_accepted` | Pass |
| UT-CA-06 | An extra "name" field is ignored, the name stays fixed (SF-03.2). | `test_catalog.UpdateDishTests.test_extra_field_cannot_rename` | Pass |
| UT-CA-07 | Invalid identifiers or body give INVALID_REQUEST and change nothing (SF-03.3 to SF-03.5, SF-03.9). | `test_catalog.UpdateDishTests.test_invalid_updates_refused` | Pass |
| UT-CA-08 | Unknown restaurant or dish gives NOT_FOUND and changes nothing (SF-03.10, SF-02.3). | `test_catalog.UpdateDishTests.test_unknown_references_refused` | Pass |

### 3.3 `orders.py` (`tests/test_orders.py`)

| ID | What is checked (requirement) | Test | Result |
|---|---|---|---|
| UT-OR-01 | OR-Q1 prices 2 x 101 and 1 x 102 at 3150 cents with current names and prices (SF-06.1, SF-06.3). | `test_orders.QuoteItemsTests.test_quote_success` | Pass |
| UT-OR-02 | Changing the quote does not change the cart or stored data. | `test_orders.QuoteItemsTests.test_quote_result_is_detached` | Pass |
| UT-OR-03 | OR-Q1 refuses an unavailable dish, an unknown dish and an unknown restaurant, with no data (SF-05.4, SF-05.6, SF-05.7). | `test_orders.QuoteItemsTests.test_quote_refusals` | Pass |
| UT-OR-04 | A valid order is recorded once with a snapshot of names and prices (SF-06.5 to SF-06.8). | `test_orders.PlaceOrderTests.test_valid_order_recorded_once` | Pass |
| UT-OR-05 | A total sent by the browser does not decide the price (SF-06.2). | `test_orders.PlaceOrderTests.test_browser_total_ignored` | Pass |
| UT-OR-06 | Malformed orders give INVALID_REQUEST and record nothing (SF-05.1 to SF-05.3, SF-05.8, SF-05.9, SF-07). | `test_orders.PlaceOrderTests.test_invalid_orders_refused_without_write` | Pass |
| UT-OR-07 | Quantities 1 and 99 are accepted (SF-05.2). | `test_orders.PlaceOrderTests.test_quantity_limits_accepted` | Pass |
| UT-OR-08 | Unknown user, restaurant or dish give NOT_FOUND and record nothing (SF-05.4 to SF-05.6, SF-07). | `test_orders.PlaceOrderTests.test_unknown_references_refused_without_write` | Pass |
| UT-OR-09 | One unavailable dish refuses the whole order, nothing recorded (SF-05.7, SF-07). | `test_orders.PlaceOrderTests.test_unavailable_dish_refuses_whole_order` | Pass |
| UT-OR-10 | A dish made unavailable after the menu was loaded is refused (SF-05.7). | `test_orders.PlaceOrderTests.test_dish_made_unavailable_after_menu_load` | Pass |
| UT-OR-11 | The price at submission applies, even if it changed after the menu was loaded (SF-06.1). | `test_orders.PlaceOrderTests.test_current_price_used` | Pass |
| UT-OR-12 | Later menu changes do not change a recorded order (SF-09.1). | `test_orders.PlaceOrderTests.test_snapshot_survives_menu_change` | Pass |
| UT-OR-13 | Each recorded order receives a new identifier (SF-06.6). | `test_orders.PlaceOrderTests.test_order_ids_increase` | Pass |
| UT-OR-14 | An empty history is an empty list (SF-08.5). | `test_orders.HistoryTests.test_empty_histories` | Pass |
| UT-OR-15 | Both histories return the same order, newest first (SF-08.1 to SF-08.4). | `test_orders.HistoryTests.test_histories_agree_and_newest_first` | Pass |
| UT-OR-16 | Both histories still agree after a menu change (SF-09.2). | `test_orders.HistoryTests.test_histories_agree_after_menu_change` | Pass |
| UT-OR-17 | Invalid or unknown identifiers are refused. | `test_orders.HistoryTests.test_history_refusals` | Pass |

## 4. Integration test cases (`tests/test_api.py`)

| ID | What is checked (requirement) | Test | Result |
|---|---|---|---|
| IT-01 | IF-01 and IF-02 return the preloaded users and restaurants. | `test_api.ReferenceAndMenuApiTests.test_users_and_restaurants` | Pass |
| IT-02 | IF-03 returns a menu, 400 for an invalid identifier, 404 for an unknown restaurant. | `test_api.ReferenceAndMenuApiTests.test_menu` | Pass |
| IT-03 | IF-04 update is visible when the menu is read again (checklist 4). | `test_api.ReferenceAndMenuApiTests.test_menu_update_survives_rereading` | Pass |
| IT-04 | IF-04 returns 415, 400 and 404 and changes nothing on rejection. | `test_api.ReferenceAndMenuApiTests.test_menu_update_errors` | Pass |
| IT-05 | IF-05 records the order, IF-06 and IF-07 return the same order (checklist 3). | `test_api.OrderApiTests.test_order_found_in_both_histories` | Pass |
| IT-06 | Totals use current backend prices and recorded orders survive menu changes (checklist 5). | `test_api.OrderApiTests.test_backend_prices_and_snapshots` | Pass |
| IT-07 | IF-05 rejects malformed orders, unknown references and unavailable dishes, with no write (checklist 6). | `test_api.OrderApiTests.test_order_rejections_without_write` | Pass |
| IT-08 | IF-06 and IF-07 return [] when empty, 400 for missing or invalid IDs, 404 for unknown ones. | `test_api.OrderApiTests.test_history_errors` | Pass |
| IT-09 | Unknown API URLs and wrong methods answer in JSON (INT-04). | `test_api.ErrorHandlingApiTests.test_unknown_url_and_method` | Pass |
| IT-10 | An unexpected exception gives 500 INTERNAL_ERROR without internal details. | `test_api.ErrorHandlingApiTests.test_unexpected_failure_hides_details` | Pass |
| IT-11 | Both pages are served by the application. | `test_api.ErrorHandlingApiTests.test_pages_served` | Pass |

## 5. Results

| | Number |
|---|---|
| Tests run | 43 |
| Passed | 43 |
| Failed or errors | 0 |

All 43 automated tests pass. The whole suite runs in less than one second.

Manual browser checks (acceptance checklist, contract section 7) are recorded in `integration_report.md`, section 3.

## 6. Coverage of the functional specification

| SF | Tests |
|---|---|
| SF-01 (selection without authentication) | IT-01, browser checklist item 1 |
| SF-02 (menu) | UT-CA-01 to UT-CA-03, IT-02 |
| SF-03 (menu update) | UT-CA-04 to UT-CA-08, IT-03, IT-04 |
| SF-04 (cart in the browser) | Browser checklist item 2, and reading of the supplied `client.js` |
| SF-05 (submission checks) | UT-OR-03, UT-OR-06 to UT-OR-10, IT-07 |
| SF-06 (current prices and recording) | UT-OR-01, UT-OR-04, UT-OR-05, UT-OR-11, UT-OR-13, IT-05, IT-06 |
| SF-07 (refusal without partial recording) | UT-OR-06, UT-OR-08, UT-OR-09, IT-07 |
| SF-08 (histories) | UT-OR-14, UT-OR-15, UT-OR-17, IT-05, IT-08 |
| SF-09 (recorded information preserved) | UT-OR-12, UT-OR-16, IT-06 |
