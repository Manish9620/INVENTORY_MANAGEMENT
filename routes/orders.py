from flask import Blueprint, request, jsonify
from models import db, Product, PurchaseOrder, SalesOrder, StockMovement

bp = Blueprint("orders", __name__, url_prefix="/orders")


def _qty(d):
    q = int(d.get("quantity") or 0)
    if q < 1:
        raise ValueError("Quantity must be at least 1")
    return q


@bp.post("/purchase")
def create_po():
    d = request.get_json(force=True)
    try:
        q, p = _qty(d), db.session.get(Product, int(d.get("product_id") or 0))
        if not p or not d.get("supplier_id"):
            raise ValueError("Product and supplier are required")
    except ValueError as e:
        return jsonify(error=str(e)), 400
    cost = float(d.get("unit_cost") or p.price)
    po = PurchaseOrder(supplier_id=d["supplier_id"], product_id=p.id, quantity=q, total=round(q * cost, 2))
    db.session.add(po)
    db.session.commit()
    return jsonify(id=po.id), 201


@bp.post("/purchase/<int:po_id>/receive")
def receive_po(po_id):
    po = db.get_or_404(PurchaseOrder, po_id)
    if po.status != "Received":
        po.status = "Received"
        po.product.stock += po.quantity
        db.session.add(StockMovement(product_id=po.product_id, type="IN", quantity=po.quantity))
        db.session.commit()
    return jsonify(ok=True)


@bp.post("/sales")
def create_so():
    d = request.get_json(force=True)
    try:
        q, p = _qty(d), db.session.get(Product, int(d.get("product_id") or 0))
        if not p or not d.get("customer_id"):
            raise ValueError("Product and customer are required")
    except ValueError as e:
        return jsonify(error=str(e)), 400
    so = SalesOrder(customer_id=d["customer_id"], product_id=p.id, quantity=q, total=round(q * p.price, 2))
    db.session.add(so)
    db.session.commit()
    return jsonify(id=so.id), 201


from models import Supplier, Customer
from routes.ui import render_table, opts, money, date


@bp.get("/purchase")
def purchase_page():
    rows = []
    for po in PurchaseOrder.query.order_by(PurchaseOrder.created_at.desc()):
        done = po.status == "Received"
        rows.append([f"PO #{po.id}", po.supplier.name, po.product.name, po.quantity, money(po.total), date(po.created_at),
                     {"badge": po.status, "color": "green" if done else "blue"},
                     {"actions": [] if done else [{"label": "Mark received", "url": f"/orders/purchase/{po.id}/receive"}]}])
    form = dict(title="New Purchase Order", url="/orders/purchase", button="New Purchase Order", fields=[
        dict(name="supplier_id", label="Supplier", type="select", options=opts(Supplier.query.all())),
        dict(name="product_id", label="Product", type="select", options=opts(Product.query.order_by(Product.name))),
        dict(name="quantity", label="Quantity", type="number", default=10),
        dict(name="unit_cost", label="Unit cost (optional)", type="number", step="0.01")])
    return render_table("Purchase Orders", "Orders placed with your suppliers",
                        ["PO", "Supplier", "Product", "Qty", "Total", "Date", "Status", "Action"], rows, form)


@bp.get("/sales")
def sales_page():
    rows = []
    for so in SalesOrder.query.order_by(SalesOrder.created_at.desc()):
        done = so.status == "Shipped"
        rows.append([f"SO #{so.id}", so.customer.name, so.product.name, so.quantity, money(so.total), date(so.created_at),
                     {"badge": so.status, "color": "green" if done else "yellow"},
                     {"actions": [] if done else [{"label": "Mark shipped", "url": f"/orders/sales/{so.id}/ship"}]}])
    form = dict(title="New Sales Order", url="/orders/sales", button="New Sales Order", fields=[
        dict(name="customer_id", label="Customer", type="select", options=opts(Customer.query.all())),
        dict(name="product_id", label="Product", type="select", options=opts(Product.query.order_by(Product.name))),
        dict(name="quantity", label="Quantity", type="number", default=1)])
    return render_table("Sales Orders", "Customer orders waiting to ship",
                        ["SO", "Customer", "Product", "Qty", "Total", "Date", "Status", "Action"], rows, form)


@bp.post("/sales/<int:so_id>/ship")
def ship_so(so_id):
    so = db.get_or_404(SalesOrder, so_id)
    if so.status != "Shipped":
        if so.product.stock < so.quantity:
            return jsonify(error=f"Only {so.product.stock} units of {so.product.name} in stock"), 400
        so.status = "Shipped"
        so.product.stock -= so.quantity
        db.session.add(StockMovement(product_id=so.product_id, type="OUT", quantity=-so.quantity))
        db.session.commit()
    return jsonify(ok=True)
