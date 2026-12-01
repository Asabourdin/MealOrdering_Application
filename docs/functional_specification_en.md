# Customer — Detailed functional specification

Baseline: initial application, without promotions — 20 November 2026. Presentation reorganized on 22 November 2026, with unchanged requirements.

This document details the [statement of requirements](requirements_en.md). It specifies expected behavior independently of the team’s chosen internal decomposition. Data formats and external response codes are specified in the HTTP annex.

References **SF-01 to SF-10** identify the functions or scopes described. Sub-references such as **SF-05.2** identify their detailed requirements. A reference to SF-05 covers its entire section.

## SF-01 — Select a customer and a restaurant

Customers, restaurants and dishes are pre-existing reference data.

| Reference | Requirement |
| --- | --- |
| SF-01.1 | Each workspace has its own restaurant selection, independent of the other workspace’s selection. |
| SF-01.2 | Selecting a customer identity does not perform authentication. |

## SF-02 — Consult a menu

The consultation concerns the selected restaurant’s menu.

| Reference | Requirement |
| --- | --- |
| SF-02.1 | The menu presents each existing dish’s identifier, name, current unit price and availability. |
| SF-02.2 | Reading a menu does not change any application data. |
| SF-02.3 | A dish is identified within its restaurant. The same identifier may be used in another restaurant. |

## SF-03 — Update a menu

The restaurant can update existing dishes in its menu.

| Reference | Requirement |
| --- | --- |
| SF-03.1 | The only editable characteristics of a dish are its price and availability. |
| SF-03.2 | The dish’s name remains unchanged. |
| SF-03.3 | Price and availability are submitted together in an update. |
| SF-03.4 | A price is a nonnegative amount expressed in whole euro cents. |
| SF-03.5 | Availability has two values: available and unavailable. |
| SF-03.6 | An accepted update changes only the relevant dish. |
| SF-03.7 | An accepted update is visible on the next consultation. |
| SF-03.8 | The application does not allow dishes to be created or deleted. |

| Reference | Situation | Expected behavior |
| --- | --- | --- |
| SF-03.9 | The update is invalid. | Reject it without changing the menu. |
| SF-03.10 | The restaurant or dish is unknown. | Reject it without changing the menu. |

## SF-04 — Prepare a cart

The supplied browser handles cart preparation before an order is submitted.

| Reference | Requirement |
| --- | --- |
| SF-04.1 | The customer can add a cart line. |
| SF-04.2 | The customer can change a cart line’s quantity. |
| SF-04.3 | The customer can remove a cart line. |
| SF-04.4 | A cart concerns a single restaurant. |
| SF-04.5 | Changing customer identity or restaurant clears the cart. |
| SF-04.6 | The displayed total is indicative. It does not fix the price of a later order. |
| SF-04.7 | The backend receives the lines only on submission. Intermediate changes stay local to the browser. |
| SF-04.8 | Intermediate cart changes do not record any order. |

## SF-05 — Check an order submission

All the following conditions must hold for a submission to be accepted. The guarantees common to every rejection are defined in SF-07.

| Reference | Acceptance condition | If the condition does not hold |
| --- | --- | --- |
| SF-05.1 | The order contains at least one line. | Reject the empty order. |
| SF-05.2 | Each quantity is an integer from 1 to 99 inclusive, excluding booleans. | Reject the invalid quantity. |
| SF-05.3 | The same dish does not occur in multiple lines. | Reject the duplicate lines. |
| SF-05.4 | Each line identifies an existing dish in the submitted restaurant’s menu. | Reject the unknown dish reference for this restaurant. |
| SF-05.5 | The submitted customer exists. | Reject the unknown customer reference. |
| SF-05.6 | The submitted restaurant exists. | Reject the unknown restaurant reference. |
| SF-05.7 | All requested dishes are available when submission is processed. | Reject the submission if a dish is unavailable. |
| SF-05.8 | Identifiers are strictly positive integers, excluding booleans. | Reject the malformed identifier. |
| SF-05.9 | All required data is present and its types are conforming. | Reject missing data or incorrect types. |

If multiple rejection reasons coexist, this baseline does not impose their checking priority.

## SF-06 — Apply current prices and record an accepted order

Pricing and recording are two expected behaviors. Grouping them in this section does not determine their allocation to internal services.

| Reference | Requirement |
| --- | --- |
| SF-06.1 | Applicable unit prices are the restaurant’s current prices when submission is processed, including changes since the customer loaded the menu. |
| SF-06.2 | A total submitted by the customer does not determine the authoritative price. |
| SF-06.3 | The total is the sum, over all lines, of quantity multiplied by the applicable unit price. |
| SF-06.4 | Amounts are whole euro cents. |
| SF-06.5 | An accepted order is recorded once for that submission. |
| SF-06.6 | The recorded order receives an identifier. |
| SF-06.7 | The recorded order receives a creation date/time following the technical annex’s UTC convention. |
| SF-06.8 | Recorded information includes the customer, restaurant, dishes and quantities, the dish names and unit prices applicable to that order, and its total. |
| SF-06.9 | The recorded order becomes accessible through both consultation journeys. |

Formula for **SF-06.3**, with unit prices in cents:

`total = sum(quantity × applicable unit price)`

Automatic duplicate-request detection is not required by this baseline. The internal representation used to preserve the recorded information is not prescribed.

## SF-07 — Refuse an order without partial recording

Rejections are expected outcomes. Their internal technical representation is defined in the supplier choices, without prescribing an error-handling mechanism in the functional specification.

| Reference | Requirement on rejection |
| --- | --- |
| SF-07.1 | The application returns a rejection with an explanatory reason. |
| SF-07.2 | No order or partial order is recorded. |
| SF-07.3 | Previously recorded orders remain unchanged. |
| SF-07.4 | Menu data remains unchanged. |
| SF-07.5 | The customer keeps the cart to correct it or submit it again. |

In particular, a dish made unavailable between menu consultation and submission falls under SF-05.7: the entire order is rejected, with the guarantees above.

## SF-08 — Retrieve customer and restaurant orders

The customer views their orders. The restaurant views orders addressed to it.

| Reference | Requirement |
| --- | --- |
| SF-08.1 | The customer workspace displays orders for the selected identity. |
| SF-08.2 | The restaurant workspace displays orders addressed to the selected restaurant. |
| SF-08.3 | Both journeys present the same information and amounts for a given order. |
| SF-08.4 | Lists are in reverse recording order. |
| SF-08.5 | An empty history is represented by an empty list. |
| SF-08.6 | The user requests data refresh. |

The restaurant’s received-order list is sufficient. No additional transmission or notification mechanism is required. Automatic polling, pagination and synchronization between pages are not required.

## SF-09 — Preserve recorded information

An order’s information describes its state when it was recorded.

| Reference | Requirement |
| --- | --- |
| SF-09.1 | Later changes to a menu’s names, prices or availability do not change a recorded order’s information or amounts. |
| SF-09.2 | Both consultation journeys continue to agree after a menu change. |

The baseline does not allow dish names to be changed (SF-03.2), but the recorded name is still part of the information to preserve.

## SF-10 — Initial version and later needs

The design-study needs below are not features to implement in the initial version.

| Reference | Retained scope |
| --- | --- |
| SF-10.1 | No promotion applies in the baseline. |
| SF-10.2 | The later promotion rule, its scope and rounding must be specified before expected test results are constructed. |
| SF-10.3 | Volatile storage is accepted initially. A restart may clear menu edits and runtime orders. |
| SF-10.4 | Persistence is a design study only. |
| SF-10.5 | Future restaurant fulfillment is a design study only. |

A future restaurant rejection concerns an already recorded order. It is distinct from SF-07’s rejection before recording.

## Reading with the other supplied documents

The [HTTP interface annex](interface_contract_en.md) fixes exchanged fields, URLs and responses. The [data-component contract](data_access_contract_en.md) fixes the supplied component’s services and guarantees. The [Supplier choices](technical_choices_en.md) identify the already selected implementation framework. None of these assigns the remaining business responsibilities to internal components on the team’s behalf.
