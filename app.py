import os
from dotenv import load_dotenv
from flask import Flask, g, jsonify, redirect, request, session, url_for
from models import db, User, Product, get_setting

load_dotenv()


def create_app():
    app = Flask(__name__)
    app.config.update(SQLALCHEMY_DATABASE_URI="sqlite:///stockpilot.db",
                      SECRET_KEY=os.environ.get("SECRET_KEY", "dev-change-this-secret"),
                      SESSION_COOKIE_SAMESITE="Lax", PERMANENT_SESSION_LIFETIME=60 * 60 * 12)
    db.init_app(app)

    from routes.ui import inr
    app.jinja_env.filters["inr"] = inr
    from routes.dashboard import bp as dashboard_bp
    from routes.products import bp as products_bp
    from routes.orders import bp as orders_bp
    from routes.stock import bp as stock_bp
    from routes.billing import bp as billing_bp
    from routes.reports import bp as reports_bp
    from routes.pages import bp as pages_bp
    from routes.auth import bp as auth_bp
    for bp in (dashboard_bp, products_bp, orders_bp, stock_bp, billing_bp, reports_bp, pages_bp, auth_bp):
        app.register_blueprint(bp)

    @app.before_request
    def require_login():
        if request.endpoint in ("auth.login", "static"):
            return
        g.user = db.session.get(User, session["uid"]) if session.get("uid") else None
        if g.user:
            return
        session.clear()
        if request.method == "GET":
            return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))
        return jsonify(error="Please sign in again"), 401

    @app.context_processor
    def inject():
        return dict(
            low_count=Product.query.filter(Product.stock < Product.reorder_level).count(),
            current_user=getattr(g, "user", None),
            company=dict(name=get_setting("business_name", "StockPilot"), address=get_setting("address"),
                         phone=get_setting("phone"), gstin=get_setting("gstin")))

    with app.app_context():
        db.create_all()
        from seed import seed, seed_invoices, seed_users
        seed()
        seed_invoices()
        seed_users()
    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=True)
