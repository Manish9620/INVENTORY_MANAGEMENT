from flask import Blueprint, request, jsonify
from models import db, Product, StockMovement

bp = Blueprint("products", __name__, url_prefix="/products")


@bp.get("/api")
def list_products():
    return jsonify([p.to_dict() for p in Product.query.all()])


@bp.post("/")
def create_product():
    d = request.get_json(force=True)
    if not d.get("name") or not d.get("sku"):
        return jsonify(error="Name and SKU are required"), 400
    if Product.query.filter_by(sku=d["sku"]).first():
        return jsonify(error="SKU already exists"), 400
    p = Product(name=d["name"], sku=d["sku"], category_id=d.get("category_id") or None,
                supplier_id=d.get("supplier_id") or None, stock=int(d.get("stock") or 0),
                reorder_level=int(d.get("reorder_level") or 0), price=float(d.get("price") or 0))
    db.session.add(p)
    db.session.flush()
    if p.stock > 0:
        db.session.add(StockMovement(product_id=p.id, type="IN", quantity=p.stock))
    db.session.commit()
    return jsonify(p.to_dict()), 201


from models import Category, Supplier, InvoiceItem, PurchaseOrder, SalesOrder
from routes.ui import render_table, opts, money


@bp.get("/")
def page():
    rows = []
    for x in Product.query.order_by(Product.name):
        low = x.stock < x.reorder_level
        rows.append([x.name, x.sku, x.category.name if x.category else "—", x.supplier.name if x.supplier else "—",
                     {"text": str(x.stock), "cls": "text-red-600 font-semibold" if low else ""}, x.reorder_level, money(x.price),
                     {"actions": [{"label": "Delete", "url": f"/products/{x.id}", "method": "DELETE",
                                   "confirm": f"Delete {x.name}?", "cls": "text-red-600"}]}])
    form = dict(title="New Product", url="/products/", button="New Product", fields=[
        dict(name="name", label="Name"), dict(name="sku", label="SKU"),
        dict(name="category_id", label="Category", type="select", options=opts(Category.query.all())),
        dict(name="supplier_id", label="Supplier", type="select", options=opts(Supplier.query.all())),
        dict(name="stock", label="Initial stock", type="number", default=0),
        dict(name="reorder_level", label="Reorder level", type="number", default=10),
        dict(name="price", label="Price (₹)", type="number", step="0.01", default=0)])
    return render_table("Products", "Everything you stock and sell",
                        ["Product", "SKU", "Category", "Supplier", "Stock", "Reorder level", "Price", "Action"], rows, form)


@bp.delete("/<int:pid>")
def delete_product(pid):
    p = db.get_or_404(Product, pid)
    used = any(m.query.filter_by(product_id=pid).count() for m in (InvoiceItem, PurchaseOrder, SalesOrder))
    if used:
        return jsonify(error=f"“{p.name}” appears in orders or invoices, so it can't be deleted"), 400
    StockMovement.query.filter_by(product_id=pid).delete()
    db.session.delete(p)
    db.session.commit()
    return jsonify(ok=True)
