# How to run the application and the tests

Prerequisite: Python 3.10 or newer. Open a terminal in the project folder

## 1. Install

macOS / Linux:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Windows PowerShell:

```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 2. Start the application

```sh
.venv/bin/python app.py
```

(On Windows: `.venv\Scripts\python.exe app.py`.)

Then open:

- client page: http://127.0.0.1:5001
- restaurant page: http://127.0.0.1:5001/restaurant

The server uses port 5001 instead of 5000, because on macOS port 5000 is taken by the AirPlay Receiver (see `docs/integration_report.md`, ADJ-01). If 5001 is busy, change the port on the last line of `app.py`

Stop the server with Ctrl+C. Data is kept in memory, so a restart clears runtime orders and menu changes

## 3. Run the tests

The tests use `unittest`, which comes with Python. No extra package is needed and the server does not need to be running

Whole suite:

```sh
.venv/bin/python -m unittest -v
```

One test file:

```sh
.venv/bin/python -m unittest tests.test_reference
.venv/bin/python -m unittest tests.test_catalog
.venv/bin/python -m unittest tests.test_orders
.venv/bin/python -m unittest tests.test_api
```

One test class or one test:

```sh
.venv/bin/python -m unittest tests.test_orders.PlaceOrderTests
.venv/bin/python -m unittest tests.test_orders.PlaceOrderTests.test_current_price_used
```

`tests/test_reference.py`, `tests/test_catalog.py` and `tests/test_orders.py` are unit tests of the business services. `tests/test_api.py` contains the integration tests through the HTTP interface. Each test is described in `docs/test_specification.md` with its ID and the requirement it checks.

## 4. Where to find the documents

- `docs/SDD.md`: software design description
- `docs/business_contracts_en.md`: contract of `quote_items`, part of the SDD
- `docs/test_specification.md`: test specification and results
- `docs/integration_report.md`: integration findings and acceptance checklist
