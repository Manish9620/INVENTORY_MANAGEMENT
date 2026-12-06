from flask import Blueprint, request, jsonify, render_template
from models import get_setting, db, Product, Customer, Invoice, InvoiceItem, StockMovement

bp = Blueprint("billing", __name__, url_prefix="/billing")
tax_rate = lambda: float(get_setting("tax_percent", "18")) / 100


@bp.get("/")
def index():
    invs = Invoice.query.order_by(Invoice.created_at.desc()).all()
    total = lambda st: sum(i.total for i in invs if st is None or i.status == st)
    return render_template("billing.html", page="Billing", invoices=invs, tax=tax_rate(),
                           products=[p.to_dict() for p in Product.query.order_by(Product.name)],
                           customers=Customer.query.all(),
                           billed=total(None), paid=total("Paid"), unpaid=total("Unpaid"))


@bp.post("/invoices")
def create_invoice():
    d = request.get_json(force=True)
    try:
        items = [(int(i["product_id"]), int(i["quantity"])) for i in d.get("items", []) if i.get("product_id")]
    except (ValueError, KeyError, TypeError):
        return jsonify(error="Invalid line items"), 400
    if not d.get("customer_id") or not items:
        return jsonify(error="Choose a customer and at least one product"), 400
    need = {}
    for pid, q in items:
        if q < 1:
            return jsonify(error="Quantities must be at least 1"), 400
        need[pid] = need.get(pid, 0) + q
    prods = {pid: db.session.get(Product, pid) for pid in need}
    for pid, q in need.items():
        if not prods[pid]:
            return jsonify(error="Unknown product"), 400
        if prods[pid].stock < q:
            return jsonify(error=f"Only {prods[pid].stock} units of {prods[pid].name} in stock"), 400
    inv = Invoice(customer_id=d["customer_id"], status="Paid" if d.get("status") == "Paid" else "Unpaid")
    db.session.add(inv)
    sub = 0
    for pid, q in items:
        inv.items.append(InvoiceItem(product_id=pid, quantity=q, unit_price=prods[pid].price))
        sub += q * prods[pid].price
    for pid, q in need.items():  # selling deducts stock, which feeds the low-stock alerts
        prods[pid].stock -= q
        db.session.add(StockMovement(product_id=pid, type="OUT", quantity=-q))
    inv.subtotal, inv.tax = round(sub, 2), round(sub * tax_rate(), 2)
    inv.total = round(inv.subtotal + inv.tax, 2)
    db.session.flush()
    inv.number = f"INV-{inv.id:04d}"
    db.session.commit()
    return jsonify(id=inv.id), 201


@bp.post("/invoices/<int:inv_id>/pay")
def pay(inv_id):
    db.get_or_404(Invoice, inv_id).status = "Paid"
    db.session.commit()
    return jsonify(ok=True)


@bp.get("/invoices/<int:inv_id>")
def view(inv_id):
    return render_template("invoice.html", inv=db.get_or_404(Invoice, inv_id), tax=tax_rate(), biz=get_setting("business_name", "StockPilot"))
