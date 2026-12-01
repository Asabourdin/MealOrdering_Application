# Supplier — Technical choices already made

Baseline: reconstruction starter — 20 November 2026.

The Customer documents define the need and expected behaviour. This note records the
technical framework already selected for the reconstruction. It is not the team's
future business-component design.

## CT-01 — Retained browser workspaces

The customer and restaurant pages are supplied and remain unchanged. HTML,
JavaScript and embedded CSS are already implemented. Their HTTP interface is fixed
by the [HTTP interface annex](interface_contract_en.md). The pages and API are served
from the same local application; no additional frontend server is needed.

## CT-02 — Python and local execution

The starter uses Python 3.10 or newer and Flask. Calls run in one process, with
sequential component calls. The initial delivery does not require SQL, authentication,
production hosting or concurrent consistency mechanisms. The README provides the
installation and launch instructions.

## CT-03 — Existing separation into layers

The starter separates HTTP handling, business operations and data access. Keep
this separation. Menu consultation is connected from the HTTP route through a
business operation to the supplied data component. The other API routes still
return static acknowledgments or lists: they are not a completed backend.

The internal business responsibilities, groupings, service signatures and
collaborations remain to design. WS1.2 guides a first case using a proposed grouping
and service signature. This starting point does not prescribe the decomposition
of the rest of the project. A page, endpoint or file does not prescribe a
business component. The supplied menu operation does not require putting every
business operation in the same module.

## CT-04 — Supplied data component

The in-memory data provider is functional. Use its public operations according to
the [data-component contract](data_access_contract_en.md), rather than its private
representation. It provides detached reads and writes and retains supplied values;
it does not decide whether an order is acceptable or calculate its total.

Its documented Python exceptions remain part of this technical interface. Replacing
it with persistent storage is a future design study, not a database implementation
task for the baseline.

## CT-05 — Business results and HTTP translation

Expected business rejections are part of a service's returned result:

- Success: `{"status": "ok", "data": ...}`. Each operation defines its data.
- Rejection: `{"status": "refused", "reason": ..., "message": ...}`, without
  successful or partial `data`.

The operation specifies its covered reasons and state guarantees. A violated
precondition is a misuse outside its guarantees unless explicitly covered.
Unexpected technical failures remain separate and must not be silently relabelled
as expected business rejections.

The HTTP layer translates the internal result into the external response fixed by
its annex. Internal business services do not return HTTP responses. The supplied
menu path illustrates this translation; it does not prescribe every internal
operation or where every validation must belong.

## CT-06 — Design and integration still to carry out

The team chooses its internal business decomposition and specifies the contracts
needed between its parts. It records its choices, diagrams and contracts in the
software design document (SDD). The contract document started in WS1.2 forms part
of it. The team connects its operations to the remaining supplied
routes and checks the externally observable behaviour against the functional specification and HTTP
annex. Endpoint allocation between partners is not imposed.

The [previous team's note](previous_design_en.md) is a historical annex. It describes
the old PoC, not the new starter and not a decomposition to copy. Use its documented
choices and symptoms as material to examine when arguing the reconstruction.

## Annexes to consult when needed

| Annex | Role |
|---|---|
| HTTP interface contract | External operations, exchanged data, response codes and integration checks. |
| Data-component contract | Available Python operations, conditions, detached data and state guarantees. |
| Previous team's note | Documented organisation of the PoC, for comparison with the proposed reconstruction. |

The supplied choices and annexes do not include a reference business architecture
or completed internal contracts. Those are part of the team's work.
