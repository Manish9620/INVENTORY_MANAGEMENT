from flask import Blueprint, request, jsonify, render_template
from models import db, Category, Supplier, Customer, Product, Invoice, SalesOrder, PurchaseOrder, Setting, get_setting
from routes.ui import render_table

bp = Blueprint("pages", __name__)
KINDS = {
    "categories": (Category, "Categories", "Group your products", "New Category"),
    "suppliers": (Supplier, "Suppliers", "Companies you buy stock from", "New Supplier"),
    "customers": (Customer, "Customers", "People and businesses you sell to", "New Customer"),
}


def usage(kind, r):
    if kind == "categories":
        return Product.query.filter_by(category_id=r.id).count()
    if kind == "suppliers":
        return Product.query.filter_by(supplier_id=r.id).count() + PurchaseOrder.query.filter_by(supplier_id=r.id).count()
    return Invoice.query.filter_by(customer_id=r.id).count() + SalesOrder.query.filter_by(customer_id=r.id).count()


@bp.get("/<any(categories,suppliers,customers):kind>")
def listing(kind):
    model, title, sub, btn = KINDS[kind]
    rows = [[r.name, usage(kind, r), {"actions": [{"label": "Delete", "url": f"/manage/{kind}/{r.id}", "method": "DELETE",
             "confirm": f"Delete {r.name}?", "cls": "text-red-600"}]}] for r in model.query.order_by(model.name)]
    form = dict(title=btn, url=f"/manage/{kind}", button=btn, fields=[dict(name="name", label="Name")])
    return render_table(title, sub, ["Name", "Linked records", "Action"], rows, form)


@bp.post("/manage/<any(categories,suppliers,customers):kind>")
def add(kind):
    name = (request.get_json(force=True).get("name") or "").strip()
    if not name:
        return jsonify(error="Name is required"), 400
    db.session.add(KINDS[kind][0](name=name))
    db.session.commit()
    return jsonify(ok=True), 201


@bp.delete("/manage/<any(categories,suppliers,customers):kind>/<int:rid>")
def remove(kind, rid):
    row = db.get_or_404(KINDS[kind][0], rid)
    if usage(kind, row):
        return jsonify(error=f"“{row.name}” is still used by other records, so it can't be deleted"), 400
    db.session.delete(row)
    db.session.commit()
    return jsonify(ok=True)


FIELDS = ("business_name", "address", "phone", "gstin")


@bp.get("/settings")
def settings():
    s = {k: get_setting(k, "StockPilot" if k == "business_name" else "") for k in FIELDS}
    s["tax_percent"] = get_setting("tax_percent", "18")
    return render_template("settings.html", page="Settings", s=s)


@bp.post("/settings")
def save_settings():
    d = request.get_json(force=True)
    try:
        tax = float(d.get("tax_percent"))
        assert 0 <= tax <= 100
    except (TypeError, ValueError, AssertionError):
        return jsonify(error="GST must be a number between 0 and 100"), 400
    values = {k: (d.get(k) or "").strip() for k in FIELDS}
    values["business_name"] = values["business_name"] or "StockPilot"
    values["tax_percent"] = f"{tax:g}"
    for k, v in values.items():
        row = db.session.get(Setting, k) or Setting(key=k)
        row.value = v
        db.session.add(row)
    db.session.commit()
    return jsonify(ok=True)
