# Meal ordering backend reconstruction, loop 1: submission contents

Backend in Python and Flask behind the two supplied pages (client and restaurant), following the functional specification and the HTTP interface contract. This file lists what the archive contains. The supplied project description is in [README.md](README.md)

## 1. Software design description

- [docs/SDD.md](docs/SDD.md): software design description
- [docs/business_contracts_en.md](docs/business_contracts_en.md): full contract of `quote_items`, started in WS1.2, part of the SDD

## 2. Test specification and results

- [docs/test_specification.md](docs/test_specification.md): test approach, every test case with the requirement it checks, results
- [docs/integration_report.md](docs/integration_report.md): integration findings

## 3. Application, test code and instructions

- [HOW_TO_RUN.md](HOW_TO_RUN.md): create the virtual environment, start the application, run the tests as a suite or individually

- Application: [app.py](app.py) (HTTP layer), [reference.py](reference.py), [catalog.py](catalog.py), [orders.py](orders.py) (business layer), [data_access.py](data_access.py) (supplied data component), [business.py](business.py) (kept for the WS1.2 notebook), [static/](static/) (supplied pages), [requirements.txt](requirements.txt)

- Tests: [tests/test_reference.py](tests/test_reference.py), [tests/test_catalog.py](tests/test_catalog.py), [tests/test_orders.py](tests/test_orders.py) (unit tests), [tests/test_api.py](tests/test_api.py) (integration tests)

## 4. Pair

- [Binome.txt](Binome.txt)

## Supplied project documents

- [Statement of requirements](docs/requirements_en.md)
- [Functional specification](docs/functional_specification_en.md)
- [Technical choices](docs/technical_choices_en.md)
- [HTTP interface contract](docs/interface_contract_en.md)
- [Data access contract](docs/data_access_contract_en.md)
- [Previous team's note](docs/previous_design_en.md)

French versions are in the same folder, with the `_fr` suffix.
