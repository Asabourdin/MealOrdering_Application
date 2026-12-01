"""Layered HTTP starter: one connected example, other responses still static."""
from flask import Flask, jsonify, request
import business

app = Flask(__name__, static_folder="static")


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


# IF-01 — GET /api/users; docs/interface_contract_en.md, section 3.
@app.get("/api/users")
def users():
    return jsonify([{"id": 1, "name": "Alex"},
                    {"id": 2, "name": "Sam"}, {"id": 3, "name": "Taylor"}])


# IF-02 — GET /api/restaurants; contract section 3.
@app.get("/api/restaurants")
def restaurants():
    return jsonify([{"id": 1, "name": "Green Kitchen"},
                    {"id": 2, "name": "Corner Cafe"}])


# IF-03 — Connected example: HTTP -> business -> data access.
# Other API routes below still need their business calls and error handling.
@app.get("/api/restaurants/<restaurant_id>/menu")
def menu(restaurant_id):
    try:
        identifier = int(restaurant_id)
    except ValueError:
        return jsonify(error={"code": "INVALID_REQUEST",
                              "message": "restaurant_id must be a positive integer."}), 400
    try:
        result = business.menu(identifier)
        if result["status"] == "refused":
            status = {"INVALID_REQUEST": 400, "NOT_FOUND": 404}[result["reason"]]
            return jsonify(error={"code": result["reason"],
                                  "message": result["message"]}), status
        return jsonify(result["data"])
    except Exception:
        app.logger.exception("Unexpected menu consultation error")
        return jsonify(error={"code": "INTERNAL_ERROR",
                              "message": "An internal error occurred."}), 500


# IF-04 — POST /api/restaurants/{restaurant_id}/menu/{dish_id}.
# Contract sections 3–4: acknowledgment only; no update in this starter.
@app.post("/api/restaurants/<int:restaurant_id>/menu/<int:dish_id>")
def update_menu(restaurant_id, dish_id):
    return jsonify(ok=True)


# IF-05 — POST /api/orders; contract sections 3–4 and starter section 6.
@app.post("/api/orders")
def create_order():
    return jsonify(order_id=1), 201


# IF-06 — GET /api/orders?user_id=...; contract section 3. Always empty.
@app.get("/api/orders")
def user_orders():
    return jsonify([])


# IF-07 — GET /api/restaurants/{restaurant_id}/orders; contract section 3.
@app.get("/api/restaurants/<int:restaurant_id>/orders")
def restaurant_orders(restaurant_id):
    return jsonify([])


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
