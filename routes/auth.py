import re
from flask import Blueprint, request, session, redirect, render_template, jsonify, g
from werkzeug.security import check_password_hash, generate_password_hash
from models import db, User
from routes.ui import render_table

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        u = User.query.filter_by(user_id=(request.form.get("user_id") or "").strip().lower()).first()
        if u and check_password_hash(u.password_hash, request.form.get("password", "")):
            session.clear()
            session["uid"], session.permanent = u.id, True
            nxt = request.args.get("next") or "/"
            return redirect(nxt if nxt.startswith("/") and not nxt.startswith("//") else "/")
        error = "Invalid user ID or password"
    return render_template("login.html", error=error)


@bp.get("/logout")
def logout():
    session.clear()
    return redirect("/login")


@bp.post("/account/password")
def change_password():
    d = request.get_json(force=True)
    if not check_password_hash(g.user.password_hash, d.get("current") or ""):
        return jsonify(error="Current password is incorrect"), 400
    if len(d.get("new") or "") < 6:
        return jsonify(error="New password must be at least 6 characters"), 400
    g.user.password_hash = generate_password_hash(d["new"])
    db.session.commit()
    return jsonify(ok=True)


@bp.get("/users")
def users():
    admin = g.user.role == "admin"
    rows = [[u.user_id, u.name, {"badge": u.role, "color": "blue" if u.role == "admin" else "yellow"},
             {"actions": [{"label": "Delete", "url": f"/manage/users/{u.id}", "method": "DELETE",
                           "confirm": f"Delete user {u.user_id}?", "cls": "text-red-600"}]
              if admin and u.id != g.user.id else []}] for u in User.query.order_by(User.user_id)]
    form = dict(title="New User", url="/manage/users", button="New User", fields=[
        dict(name="user_id", label="User ID"), dict(name="name", label="Full name"),
        dict(name="password", label="Password (min 6 characters)", type="password"),
        dict(name="role", label="Role", type="select", default="staff", options=[("staff", "Staff"), ("admin", "Admin")])]) if admin else None
    return render_table("Users", "People who can sign in" + ("" if admin else " (only admins can add or remove users)"),
                        ["User ID", "Name", "Role", "Action"], rows, form)


@bp.post("/manage/users")
def add_user():
    if g.user.role != "admin":
        return jsonify(error="Only admins can add users"), 403
    d = request.get_json(force=True)
    uid = (d.get("user_id") or "").strip().lower()
    if not re.fullmatch(r"[a-z0-9_.-]{3,30}", uid):
        return jsonify(error="User ID must be 3–30 letters, numbers, dots, dashes or underscores"), 400
    if User.query.filter_by(user_id=uid).first():
        return jsonify(error="That user ID is already taken"), 400
    if not (d.get("name") or "").strip() or len(d.get("password") or "") < 6:
        return jsonify(error="Name and a password of at least 6 characters are required"), 400
    db.session.add(User(user_id=uid, name=d["name"].strip(), role="admin" if d.get("role") == "admin" else "staff",
                        password_hash=generate_password_hash(d["password"])))
    db.session.commit()
    return jsonify(ok=True), 201


@bp.delete("/manage/users/<int:rid>")
def delete_user(rid):
    if g.user.role != "admin":
        return jsonify(error="Only admins can remove users"), 403
    if rid == g.user.id:
        return jsonify(error="You can't delete your own account"), 400
    db.session.delete(db.get_or_404(User, rid))
    db.session.commit()
    return jsonify(ok=True)
