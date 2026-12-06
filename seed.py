from datetime import datetime
from models import db, Category, Supplier, Customer, Product, PurchaseOrder, SalesOrder, StockMovement

D = lambda s: datetime.strptime(s, "%Y-%m-%d %H:%M")


def seed():
    if Product.query.first():
        return
    cats = {k: Category(name=k) for k in ("Electronics", "Beauty", "Home", "Office")}
    sups = [Supplier(name=n) for n in ("TechSupply Co.", "Global Parts Ltd.", "Nordic Components", "Pacific Trading")]
    custs = [Customer(name=n) for n in ("Acme Corp", "Brightwave Ltd", "Delta Retail")]
    db.session.add_all(list(cats.values()) + sups + custs)
    db.session.flush()

    catalog = {  # SKU prefix -> (category, supplier index, base price, names)
        "ELEC": ("Electronics", 0, 24.0, ["Wireless Earbuds", "Bluetooth Speaker", "USB-C Cable 2m", "Phone Charger 20W",
                                         "Smart Watch", "Power Bank 10000mAh", "Laptop Stand", "Webcam HD"]),
        "BEAU": ("Beauty", 1, 12.0, ["Face Moisturizer", "Vitamin C Serum", "Sunscreen SPF50", "Lip Balm", "Hand Cream"]),
        "HOME": ("Home", 2, 18.0, ["Scented Candle", "Desk Lamp", "Storage Basket", "Throw Blanket", "Ceramic Mug"]),
        "OFFC": ("Office", 3, 6.0, ["Notebook A5", "Gel Pens Pack", "Desk Organizer", "Sticky Notes", "Whiteboard Markers"]),
    }
    stocks = [85, 60, 100, 75, 55, 95, 70, 40, 65, 80, 50, 90, 60, 75, 45, 100, 55, 70, 65, 80, 60]
    stocks.append(1499 - sum(stocks))  # 22 healthy products + Power Bank (1 unit) = exactly 1,500
    stocks = iter(stocks)

    products, byname = [], {}
    for prefix, (cat, si, price, names) in catalog.items():
        for i, name in enumerate(names, 1):
            low = name == "Power Bank 10000mAh"
            p = Product(name=name, sku=f"{prefix}-{i:03d}", category_id=cats[cat].id,
                        supplier_id=None if low else sups[si].id,
                        stock=1 if low else next(stocks), reorder_level=10, price=float(int((price + i * 3.5) * 60 // 10 * 10 + 9)))
            products.append(p)
            byname[name] = p
    db.session.add_all(products)
    db.session.flush()

    for sup, prod, qty, total, status, date in [
        (0, "Wireless Earbuds", 100, 2500.00, "Received", "2025-11-15 10:00"),
        (1, "Vitamin C Serum", 60, 1840.00, "Ordered", "2025-11-10 10:00"),
        (2, "Desk Lamp", 40, 960.00, "Ordered", "2025-11-05 10:00")]:
        db.session.add(PurchaseOrder(supplier_id=sups[sup].id, product_id=byname[prod].id, quantity=qty,
                                     total=total, status=status, created_at=D(date)))
    for c, prod, q, date in [(0, "Smart Watch", 10, "2025-11-28 09:00"), (1, "Scented Candle", 4, "2025-11-26 09:00"),
                             (2, "Notebook A5", 20, "2025-11-24 09:00")]:
        p = byname[prod]
        db.session.add(SalesOrder(customer_id=custs[c].id, product_id=p.id, quantity=q,
                                  total=round(q * p.price, 2), created_at=D(date)))
    for prod, t, q, date in [("Face Moisturizer", "ADJUSTMENT", 10, "2025-12-02 09:00"),
                             ("Wireless Earbuds", "IN", 25, "2025-12-01 09:00"),
                             ("Power Bank 10000mAh", "OUT", -4, "2025-11-30 09:00"),
                             ("Desk Lamp", "IN", 40, "2025-11-28 09:00"),
                             ("Notebook A5", "OUT", -12, "2025-11-26 09:00"),
                             ("Sunscreen SPF50", "ADJUSTMENT", -3, "2025-11-24 09:00")]:
        db.session.add(StockMovement(product_id=byname[prod].id, type=t, quantity=q, created_at=D(date)))
    db.session.commit()


def seed_invoices():
    """Demo sales history over the last 30 days so the analytics charts have data."""
    import random
    from datetime import timedelta
    from models import Invoice, InvoiceItem
    if Invoice.query.first():
        return
    rnd, now = random.Random(7), datetime.utcnow()
    prods, custs = Product.query.filter(Product.stock >= 10).all(), Customer.query.all()
    for days_ago in sorted(rnd.sample(range(30), 24), reverse=True):
        inv = Invoice(customer_id=rnd.choice(custs).id, status="Paid" if rnd.random() < 0.8 else "Unpaid",
                      created_at=now - timedelta(days=days_ago, hours=rnd.randint(0, 8)))
        sub = 0
        for p in rnd.sample(prods, rnd.randint(1, 3)):
            q = rnd.randint(1, 6)
            inv.items.append(InvoiceItem(product_id=p.id, quantity=q, unit_price=p.price))
            sub += q * p.price
        inv.subtotal, inv.tax = round(sub, 2), round(sub * 0.18, 2)
        inv.total = round(inv.subtotal + inv.tax, 2)
        db.session.add(inv)
        db.session.flush()
        inv.number = f"INV-{inv.id:04d}"
    db.session.commit()


def seed_users():
    from models import User
    from werkzeug.security import generate_password_hash
    if User.query.first():
        return
    db.session.add(User(user_id="admin", name="Olympia Mueller", role="admin",
                        password_hash=generate_password_hash("admin123")))
    db.session.commit()
