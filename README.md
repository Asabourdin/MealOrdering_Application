# Meal ordering project — backend reconstruction

The code is in English. Project documents are provided in French and English. A team built a proof of concept and the interfaces to validate the user journeys. Adding promotions exposed regressions: historical amounts changed, and the Client and Restaurant histories could disagree about the same order. Initial corrections required changes in several treatments. Agathe has decided to rebuild the small backend before operational use. Your team takes over that work, retaining the validated pages and their HTTP contract. The PoC source is not supplied for this design activity; its organization note provides a comparison point.

The supplied Python server is a new layered skeleton prepared for this takeover. It separates HTTP handling, business operations and data access. One complete read path, menu consultation, is connected as an example; the other API routes still return static responses. The skeleton is not the former backend and is not evidence of how that backend was designed. A working in-memory data provider is supplied separately. No intentional format defect is present.

## Frontend workspaces

Two independent pages support clients (menu, browser cart, submission and order history) and restaurants (price/availability updates and incoming orders). Each page has its own restaurant selector; selections are not synchronized. No role authentication is implemented: both pages are accessible for classroom testing. Menu management updates existing dishes only; it does not add or delete dishes.

## Project documents

Start with three documents, organised by project responsibility:

| Responsibility | English | Français | Purpose |
|---|---|---|---|
| MOA — client | [Statement of requirements / cahier des charges](docs/requirements_en.md) | [Français](docs/requirements_fr.md) | Need, users, initial scope and later needs. |
| MOA — client | [Detailed functional specification / SFD](docs/functional_specification_en.md) | [Français](docs/functional_specification_fr.md) | Observable behaviours, business rules and guarantees. |
| MOE — supplier | [Technical choices already made](docs/technical_choices_en.md) | [Français](docs/technical_choices_fr.md) | Retained framework, supplied parts and decisions still to make. |

The MOE note points to its technical annexes: the HTTP interface contract and the
supplied data-component contract. The previous team's organisation note is a
historical annex, not a description of the new starter. Consult these annexes when
you need their details; they are not additional project-cadrage documents.

## Supplied code

- `app.py`: Flask routes and API-call logging; menu consultation is connected,
  while the other API routes still return static responses.
- `business.py`: one supplied menu operation, independent of Flask. It does not
  prescribe the remaining business components or contracts.
- `data_access.py`: functional in-memory provider, used through its public contract.
- `static/client.html`, `static/client.js`, `static/restaurant.html` and
  `static/restaurant.js`: fixed workspaces, with CSS embedded in each HTML file.
- `requirements.txt`: Flask dependency.

## Initial local deployment

Prerequisite: Python 3.10 or newer and access to the Python package index for installation. Extract this project and open a terminal inside its directory (the one containing app.py).

### macOS / Linux

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

### Windows PowerShell

```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000 for the client and http://127.0.0.1:5000/restaurant for the restaurant. You can keep them in separate tabs. Flask serves both the page and API, so no CORS setup or second server is needed. Do not open the HTML files directly. Stop the server with Ctrl+C. After editing Python, stop and restart it. After editing supplied files as the instructor, reload the browser. Students must keep those files unchanged.

If port 5000 is occupied, change the port in the final line of app.py and use the corresponding browser URL. The server binds to the local computer only. This deployment is for local teaching, not internet publication; a production deployment is outside the exercise.

## First-run check

1. Select any of the three users and either restaurant. Menu consultation follows `app.py` → `business.menu` → `data_access.read_menu`; each restaurant shows its own menu from the data provider.
2. Add a dish, change its quantity and remove it. These actions stay inside the browser; they do not call the backend.
3. Submit a nonempty cart. The backend acknowledges order 1, then the client history and restaurant incoming orders remain empty. This is expected: the starter saves nothing.
4. Open the restaurant page, change a price or availability in menu management and save. The acknowledgment succeeds, but the menu reloads the original values.
5. Observe API calls printed in the terminal. Each route comment maps to IF-01 through IF-07 in the contract.

The pages do not poll or share browser state. After an action in one page, use Refresh in the other page to observe backend changes. This is especially useful for verifying menu changes and order recording once the backend is implemented.

## Business results and refusals

Expected business refusals are returned outcomes. Use the success/refusal
convention and HTTP translation described in **CT-05** of the
[MOE technical choices](docs/technical_choices_en.md). The supplied menu path
illustrates this convention. Unexpected technical failures and violated
preconditions remain distinct from expected business refusals.

This convention does not decide the business decomposition or where every
validation belongs. WS1.2 starts work on this project with the supplied component
and a limited contract-writing case. The later testing workshop also works on the
same project. During the investigation, study cohesion and coupling criteria,
examine the previous organisation, design the collaborations and contract
composition, and choose coherent representations. The remaining work is not just
copying the workshop's contract for every route. WS1.1 is the HTTP/Flask
familiarisation. The optional MVC exploration uses the project's existing workflows
without changing the supplied frontend; it remains outside the required work.

## Student implementation scope

Rebuild the behaviour specified by the SFD and realised through the external interface: menu consultation and updates, order validation and recording, and retrieval for users and restaurants. Identify the relevant business responsibilities and choose their grouping into internal components and services. The two pages, URL paths and supplied storage entities do not prescribe that decomposition.

Keep the supplied HTTP / business / data-access separation. The menu example supplies one operation and its signature. WS1.2 guides a limited first case using a proposed grouping and service signature. Beyond that case, the business responsibilities, groupings, service signatures and collaborations remain your decisions. Use the provided data-access component through its public contract. Connect the other routes to the operations you design and specify the contracts needed when one business part uses another. The example is not a requirement to put all business logic in `business.py`. Endpoint allocation between partners is not imposed. Promotion handling is excluded from loop 1, including any dedicated promotion engine or configuration screen. A simple promotion will be an evolution and testing case in loop 2. No SQL, authentication, cookies, payments, frontend development or deployment pipeline is required.

For the first loop, prepare a defensible design: a reconstruction proposal justified against the documented previous organization, internal service contracts and coherent representations of structure and accepted/refused order processing. Explain what you retain or change and the work your choices add. Distinguish documented choices from hypotheses about the PoC implementation; two newly invented architectures are not required. Functional analysis supports these choices; no separate requirements dossier or complete backend implementation is due at the first synthesis session. Continue the design after WS1.2; the workshop only starts one service contract.

Describe the future restaurant fulfillment behavior in your software design document (SDD) without implementing it or changing the current code for it. Include proposed interactions and ownership, accepted/refused orders, preparation, delivery and delivery confirmation.

Integration evidence should distinguish an HTTP acknowledgment from an actual recorded result. Use the contract's acceptance checklist; capture interface discrepancies and any temporary compatibility work in an integration report.

## Shared design and development

Both partners contribute to the functional analysis, architecture and internal contracts. Allocate implementation work after identifying the responsibilities and collaborations. Keep integration responsibility shared. Endpoint counts alone do not measure workload: validating and recording an order is more demanding than reading a list. The consumer of a page does not determine ownership of the corresponding backend treatment.

## Design and implementation notes

The interface contract was drafted before the implementation. The browser and route skeleton were then checked against it. The final contract clarifies browser-only cart ownership, integer-cent prices, authoritative backend pricing, snapshot orders and static starter acknowledgments. Beyond the supplied menu example, the shared result envelope and the limited case guided in WS1.2, business-service signatures, responsibility groupings and collaborations remain student design decisions.

The fixed frontend uses standard browser JavaScript. It makes GET requests for reads and POST requests for mutations; Flask handles these basic mechanisms in the supplied routes. Flask is pinned to the version verified for this delivery (3.1.3). For identical environments across a cohort, the instructor can additionally freeze transitive dependencies after validating the classroom setup.

## Working through WS1.2

Use the project files with WS1.2. Place the notebook alongside the project's `app.py`, keeping the other files and documents in their existing locations. This is the project's application, not the small `app.py` used in WS1.1. If both sets of files are in the same working directory, replace the earlier application with the project's version. Working notebooks are not part of the backend code deliverable.

Follow the workshop to consult the documents and use the data component as needed. Its contract example is available as a reference if you get stuck. The supplied component is assumed to satisfy its contract. The tasks concern using its operations and designing and implementing your business logic.

Most of the workshop calls the components directly from Python, without starting the project application. The final browser exercise uses a separate demonstration route in the notebook. It displays pricing only and does not record an order or replace the project's HTTP contract. The server management code is supplied.

Keep the internal contracts and diagrams started in the workshop as parts of the SDD. Continue them for the remaining project responsibilities. Menu consultation is already connected, while the other API routes still need their business implementation. No database implementation is requested.
