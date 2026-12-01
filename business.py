"""One supplied business operation, independent of Flask.

Keep the HTTP / business / data-access separation. The remaining business
components, responsibilities and contracts are still design decisions.
"""
import data_access


def menu(restaurant_id: int) -> dict:
    """Return a business result without changing stored data.

    Success: {"status": "ok", "data": detached menu records}.
    Covered refusals: INVALID_REQUEST for an invalid identifier,
    NOT_FOUND for an unknown restaurant. No menu data is returned on refusal.
    HTTP responses belong to app.py; unexpected failures are not refusals.
    """
    if type(restaurant_id) is not int or restaurant_id <= 0:
        return {"status": "refused", "reason": "INVALID_REQUEST",
                "message": "restaurant_id must be a positive integer."}
    try:
        dishes = data_access.read_menu(restaurant_id)
    except KeyError:
        return {"status": "refused", "reason": "NOT_FOUND",
                "message": "Restaurant not found."}
    return {"status": "ok", "data": dishes}
