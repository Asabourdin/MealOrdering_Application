"""HTTP layer: reads requests, calls one business service, builds the response.

Business services return {"status": "ok", "data": ...} or
{"status": "refused", "reason": ..., "message": ...} (CT-05).
The helpers below turn these results into the HTTP responses of
docs/interface_contract_en.md, section 5.
"""
from flask import Flask, jsonify, request
from werkzeug.exceptions import BadRequest
import catalog
import orders
import reference

app = Flask(__name__, static_folder="static")


# ---------------------------------------------------------------------------
# Shared helpers (used by every API route, including IF-05)
# ---------------------------------------------------------------------------

# Business refusal reason -> HTTP status (interface contract, section 5).
STATUS_BY_REASON = {
    "INVALID_REQUEST": 400,
    "NOT_FOUND": 404,
    "DISH_UNAVAILABLE": 409,
}


def error_response(code: str, message: str, status: int):
    """Build the error shape of the contract: {"error": {"code", "message"}}."""
    return jsonify(error={"code": code, "message": message}), status


def refusal_response(result: dict):
    """Turn a business refusal into its HTTP error (400, 404 or 409).

    An unknown reason raises KeyError: the route's except block then
    returns a 500, because it means a bug, not an expected refusal.
    """
    return error_response(result["reason"], result["message"],
                          STATUS_BY_REASON[result["reason"]])


def internal_error(context: str):
    """Log the unexpected exception and return 500 without internal details."""
    app.logger.exception(context)
    return error_response("INTERNAL_ERROR", "An internal error occurred.", 500)


def parse_id(raw):
    """Convert a path or query parameter to int, or None if it is not an integer.

    Only plain ASCII digits are accepted. Python's int() alone would also accept
    " 1", "+1", "1_0" (read as 10) or non-Latin digits, which are not identifiers.
    The business service still checks that the value is strictly positive and
    that the record exists.
    """
    if isinstance(raw, str) and raw.isascii() and raw.isdigit():
        return int(raw)
    return None


def read_json_body():
    """Return (body, None) if the request has a JSON body, else (None, error response).

    415 if the body is not sent as application/json, 400 if the JSON is invalid.
    The content of the body is checked by the business service, not here.
    """
    if not request.is_json:
        return None, error_response("UNSUPPORTED_MEDIA_TYPE",
                                    "The request body must be sent as application/json.", 415)
    try:
        body = request.get_json()
    except BadRequest:
        return None, error_response("INVALID_REQUEST", "The request body is not valid JSON.", 400)
    # A valid JSON value of the wrong shape (null, a list...) is passed on:
    # the business service refuses it with a precise message.
    return body, None


# Contract section 2: all API responses are JSON
@app.errorhandler(404)
def unknown_url(error):
    if request.path.startswith("/api/"):
        return error_response("NOT_FOUND", "This API endpoint does not exist.", 404)
    return error


@app.errorhandler(405)
def wrong_method(error):
    if request.path.startswith("/api/"):
        return error_response("INVALID_REQUEST",
                              f"Method {request.method} is not allowed on this endpoint.", 405)
    return error


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

@app.before_request
def log_api_call():
    if request.path.startswith("/api/"):
        print(request.method, request.path, dict(request.args),
              request.get_json(silent=True), flush=True)


@app.get("/")
def frontend():
    return app.send_static_file("client.html")


@app.get("/restaurant")
def restaurant_frontend():
    return app.send_static_file("restaurant.html")


# ---------------------------------------------------------------------------
# API routes
# ---------------------------------------------------------------------------

# IF-01 — GET /api/users. Calls RF-01 (reference.list_users).
@app.get("/api/users")
def users():
    try:
        return jsonify(reference.list_users()["data"])
    except Exception:
        return internal_error("Unexpected user list error")


# IF-02 — GET /api/restaurants. Calls RF-02 (reference.list_restaurants).
@app.get("/api/restaurants")
def restaurants():
    try:
        return jsonify(reference.list_restaurants()["data"])
    except Exception:
        return internal_error("Unexpected restaurant list error")


# IF-03 — GET /api/restaurants/{restaurant_id}/menu. Calls CA-01 (catalog.menu).
@app.get("/api/restaurants/<restaurant_id>/menu")
def menu(restaurant_id):
    try:
        identifier = parse_id(restaurant_id)
        if identifier is None:
            return error_response("INVALID_REQUEST",
                                  "restaurant_id must be a positive integer.", 400)
        result = catalog.menu(identifier)
        if result["status"] == "refused":
            return refusal_response(result)
        return jsonify(result["data"])
    except Exception:
        return internal_error("Unexpected menu consultation error")


# IF-04 — POST /api/restaurants/{restaurant_id}/menu/{dish_id}
# Calls CA-02 (catalog.update_dish). Body: {"price_cents": int, "available": bool}
@app.post("/api/restaurants/<restaurant_id>/menu/<dish_id>")
def update_menu(restaurant_id, dish_id):
    try:
        body, error = read_json_body()
        if error:
            return error
        rid, did = parse_id(restaurant_id), parse_id(dish_id)
        if rid is None or did is None:
            return error_response("INVALID_REQUEST",
                                  "Identifiers must be positive integers.", 400)
        result = catalog.update_dish(rid, did, body)
        if result["status"] == "refused":
            return refusal_response(result)
        return jsonify(ok=True)
    except Exception:
        return internal_error("Unexpected menu update error")


# IF-05 — POST /api/orders. Calls OR-01 (orders.place_order)
# Body: {"user_id": int, "restaurant_id": int, "items": [{"dish_id": int, "quantity": int}]}
# Success is 201 with the ID of the order that was really recorded
@app.post("/api/orders")
def create_order():
    try:
        body, error = read_json_body()
        if error:
            return error
        result = orders.place_order(body)
        if result["status"] == "refused":
            return refusal_response(result)
        return jsonify(order_id=result["data"]["order_id"]), 201
    except Exception:
        return internal_error("Unexpected order submission error")


# IF-06 — GET /api/orders?user_id=... Calls OR-02 (orders.orders_of_user).
@app.get("/api/orders")
def user_orders():
    try:
        # The user filter is required: missing or not an integer gives 400.
        user_id = parse_id(request.args.get("user_id"))
        if user_id is None:
            return error_response("INVALID_REQUEST",
                                  "user_id is required and must be a positive integer.", 400)
        result = orders.orders_of_user(user_id)
        if result["status"] == "refused":
            return refusal_response(result)
        return jsonify(result["data"])
    except Exception:
        return internal_error("Unexpected user history error")


# IF-07 — GET /api/restaurants/{restaurant_id}/orders. Calls OR-03 (orders.orders_of_restaurant).
# Plain parameter instead of <int:...>, so an invalid ID gets a JSON 400
# instead of Flask's HTML 404 page.
@app.get("/api/restaurants/<restaurant_id>/orders")
def restaurant_orders(restaurant_id):
    try:
        identifier = parse_id(restaurant_id)
        if identifier is None:
            return error_response("INVALID_REQUEST",
                                  "restaurant_id must be a positive integer.", 400)
        result = orders.orders_of_restaurant(identifier)
        if result["status"] == "refused":
            return refusal_response(result)
        return jsonify(result["data"])
    except Exception:
        return internal_error("Unexpected restaurant history error")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001)
