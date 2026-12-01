# Supplier historical annex — PoC team's organization note

This annex accompanies the supplier choices. It describes the previous prototype, not the retained technical framework of the reconstruction.

The team responsible for the proof of concept and the interfaces built a small backend to validate the user journeys. The demonstration used fixed menus and test data. Extending it with promotions exposed changing historical amounts and different totals for the same order in the Client and Restaurant histories. Initial corrections required changes in several processing functions.

Agathe has decided to rebuild this small backend before operational use, retaining the validated pages and their HTTP exchanges. The PoC source is not supplied for this design activity. The following extract describes the previous organization, not the new decomposition to adopt.

> To make progress in parallel, we divided the backend into two modules, Client and Restaurant, matching the uses of the two pages.
>
> Client handles menu consultation, order submission and a client's order history. Restaurant handles menu updates and incoming-order consultation. Within each module, functions combine HTTP exchanges, checks and data manipulation.
>
> Both modules read and write a common store. Each history separately prepares an order's descriptions and amounts. No direct call between Client and Restaurant is planned. Internal calls are described by their names, arguments and returned results.

Use the reported symptoms and documented choices to formulate hypotheses and justify your reconstruction. The extract does not provide the exact implementation or a complete diagnosis.

Promotion handling is excluded from cycle 1. It will be introduced as an evolution and testing case in cycle 2. Cycle 1 still requires current prices at submission, stable recorded names and prices, and consistent order histories.

The supplied layered Flask starter and working data provider are supports for the reconstruction. Menu consultation is connected as one example; the other routes are still static. Business rejections in the reconstruction are explicit results, as described in the project README. These supports are not the previous PoC. Their contracts are in `interface_contract_en.md` and `data_access_contract_en.md`.
