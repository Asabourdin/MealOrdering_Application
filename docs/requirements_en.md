# Customer — Statement of requirements

Baseline: initial application, without promotions — 20 November 2026.

## Purpose

The meal-ordering platform needs a small application through which customers can
consult restaurant menus, place orders and retrieve their orders. Restaurants need
to update their existing dishes and consult the orders they receive.

The first prototype demonstrated these journeys. Its evolution exposed
inconsistencies, and the application has not entered operational use. The platform
has commissioned a reconstruction of the backend, keeping the validated pages and
their external exchanges.

## Users and expected services

| User | Expected services |
|---|---|
| Customer | Choose an identity and a restaurant; consult a menu; prepare a cart; submit an order; retrieve their orders. |
| Restaurant | Select its workspace; update prices and availability; retrieve received orders. |

An order must reflect the information applicable when it is submitted. Once
recorded, it must keep its original information and be presented consistently in
the customer and restaurant workspaces. An unsuccessful submission must not leave
a partially recorded order.

## Initial scope

The first delivered version covers menu consultation and updates, order submission
and order consultation. Users, restaurants and dishes already exist. The application
does not create or delete dishes.

Authentication, payment, promotion handling and operational delivery tracking are
outside this initial version. A later promotion rule will be specified separately.

Two further needs are to be examined in the design only: retaining data across
restarts, and following a restaurant's acceptance/rejection, preparation, delivery
and delivery confirmation. Their implementation is not required in this baseline.

## Constraints and acceptance

The validated browser workspaces and their external interface must be retained.
The reconstruction must fit the technical framework and supplied component
described by the supplier. The initial demonstrator may use volatile data.

The platform will assess the resulting application against the [detailed
functional specification](functional_specification_en.md). The technical
interface annex specifies how these behaviours are observed through the supplied
pages. Internal business components and their contracts are to be designed by the
development team; this document does not prescribe them.
