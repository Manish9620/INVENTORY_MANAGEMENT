import csv, io
from datetime import datetime, timedelta
from flask import Blueprint, render_template, Response
from sqlalchemy import func
from models import db, Product, Category, Invoice, InvoiceItem

bp = Blueprint("reports", __name__, url_prefix="/reports")


@bp.get("/")
def index():
    today = datetime.utcnow().date()
    start = datetime.combine(today - timedelta(days=29), datetime.min.time())
    invs = Invoice.query.filter(Invoice.created_at >= start).all()
    daily = {today - timedelta(days=i): 0 for i in range(29, -1, -1)}
    for i in invs:
        daily[i.created_at.date()] = daily.get(i.created_at.date(), 0) + i.total
    rev = func.sum(InvoiceItem.quantity * InvoiceItem.unit_price)
    j = lambda q: q.join(Invoice, Invoice.id == InvoiceItem.invoice_id).filter(Invoice.created_at >= start)
    top = j(db.session.query(Product.name, rev).join(InvoiceItem, InvoiceItem.product_id == Product.id)
            ).group_by(Product.id).order_by(rev.desc()).limit(5).all()
    cats = j(db.session.query(Category.name, rev).join(Product, Product.category_id == Category.id)
             .join(InvoiceItem, InvoiceItem.product_id == Product.id)).group_by(Category.id).all()
    revenue = sum(i.total for i in invs)
    return render_template(
        "reports.html", page="Reports",
        kpi=dict(revenue=revenue, count=len(invs), avg=revenue / len(invs) if invs else 0,
                 outstanding=sum(i.total for i in Invoice.query.filter_by(status="Unpaid")),
                 value=db.session.query(func.coalesce(func.sum(Product.stock * Product.price), 0)).scalar()),
        labels=[d.strftime("%b %d") for d in daily], values=[round(v, 2) for v in daily.values()],
        top=[(n, round(v, 2)) for n, v in top], cats=[(n, round(v, 2)) for n, v in cats],
        low=Product.query.filter(Product.stock < Product.reorder_level).order_by(Product.stock).limit(6).all())


@bp.get("/export.csv")
def export():
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Invoice", "Date", "Customer", "Status", "Subtotal", "Tax", "Total"])
    for i in Invoice.query.order_by(Invoice.created_at):
        w.writerow([i.number, i.created_at.date(), i.customer.name, i.status, i.subtotal, i.tax, i.total])
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=invoices.csv"})
