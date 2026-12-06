from flask import render_template

date = lambda d: d.strftime("%b %d, %Y")
opts = lambda rows: [(r.id, r.name) for r in rows]


def inr(v):
    """Format as Indian rupees with lakh/crore grouping, e.g. ₹12,34,567.50"""
    v = float(v or 0)
    whole, frac = f"{abs(v):.2f}".split(".")
    head, tail = whole[:-3], whole[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return f"{'-' if v < 0 else ''}₹{','.join(parts + [tail])}.{frac}"


money = inr


def render_table(page, subtitle, columns, rows, form=None):
    if form:
        form["defaults"] = {f["name"]: f.get("default", "") for f in form["fields"]}
    return render_template("table.html", page=page, subtitle=subtitle, columns=columns, rows=rows, form=form)
