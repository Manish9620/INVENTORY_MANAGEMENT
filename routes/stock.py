from flask import Blueprint, request, jsonify
from models import db, Product, StockMovement

bp = Blueprint("stock", __name__, url_prefix="/stock")


@bp.post("/move")
def move():
    d = request.get_json(force=True)
    p = db.session.get(Product, int(d.get("product_id") or 0))
    qty, kind = int(d.get("quantity") or 0), d.get("type")
    if not p or qty == 0 or kind not in ("IN", "OUT", "ADJUSTMENT"):
        return jsonify(error="Choose a product and a non-zero quantity"), 400
    signed = {"IN": abs(qty), "OUT": -abs(qty), "ADJUSTMENT": qty}[kind]
    if p.stock + signed < 0:
        return jsonify(error=f"Only {p.stock} units in stock"), 400
    p.stock += signed
    db.session.add(StockMovement(product_id=p.id, type=kind, quantity=signed))
    db.session.commit()
    return jsonify(stock=p.stock)


from models import StockMovement
from routes.ui import render_table, opts, date


@bp.get("/")
def page():
    color = {"IN": "green", "OUT": "red", "ADJUSTMENT": "yellow"}
    rows = [[date(m.created_at), m.product.name,
             {"badge": "Adjustment" if m.type == "ADJUSTMENT" else m.type, "color": color[m.type]},
             {"text": f"{m.quantity:+d}", "cls": "font-medium"}]
            for m in StockMovement.query.order_by(StockMovement.created_at.desc()).limit(200)]
    form = dict(title="Record Stock Movement", url="/stock/move", button="Record Movement", fields=[
        dict(name="product_id", label="Product", type="select", options=opts(Product.query.order_by(Product.name))),
        dict(name="type", label="Type", type="select", default="IN",
             options=[("IN", "Stock in"), ("OUT", "Stock out"), ("ADJUSTMENT", "Adjustment (+ or −)")]),
        dict(name="quantity", label="Quantity", type="number", default=1)])
    return render_table("Stock Movements", "Every change to your stock levels", ["Date", "Product", "Type", "Quantity"], rows, form)
