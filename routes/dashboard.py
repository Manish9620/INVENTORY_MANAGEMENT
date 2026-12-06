from flask import Blueprint, render_template
from sqlalchemy import func
from models import db, Product, PurchaseOrder, SalesOrder, StockMovement, Supplier, Customer, Category

bp = Blueprint("dashboard", __name__)


@bp.get("/")
def index():
    kpi = dict(
        products=Product.query.count(),
        units=db.session.query(func.coalesce(func.sum(Product.stock), 0)).scalar(),
        open_po=PurchaseOrder.query.filter_by(status="Ordered").count(),
        open_so=SalesOrder.query.filter_by(status="Open").count(),
    )
    low = Product.query.filter(Product.stock < Product.reorder_level).order_by(Product.stock).all()
    return render_template(
        "dashboard.html", page="Dashboard", kpi=kpi,
        low=[p.to_dict() for p in low],
        movements=StockMovement.query.order_by(StockMovement.created_at.desc()).limit(6).all(),
        pos=PurchaseOrder.query.order_by(PurchaseOrder.created_at.desc()).limit(4).all(),
        products=Product.query.order_by(Product.name).all(),
        suppliers=Supplier.query.all(), customers=Customer.query.all(), categories=Category.query.all(),
    )
