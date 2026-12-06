# StockPilot — Inventory, Billing & Sales Analytics

A web-based inventory, billing and sales analytics system for small businesses, with a dashboard, low-stock alerts, GST invoices (in ₹), reports and user login.

## Features
- Dashboard with KPIs, low-stock alerts, recent stock movements and purchase orders
- Products, categories, suppliers, customers, purchase orders, sales orders, stock movements
- Billing: multi-line invoices with GST, automatic stock deduction, printable invoices
- Sales analytics: daily revenue, revenue by category, top products, CSV export
- Login with user IDs, admin/staff roles, editable company details

## Tech Stack
Python · Flask · SQLAlchemy · SQLite · Tailwind CSS · Alpine.js · Chart.js

## Quick Start
```bash
python -m venv venv
venv\Scripts\activate            # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env           # Mac/Linux: cp .env.example .env
python app.py                    # http://127.0.0.1:5000
```
Default login: user ID `admin`, password `admin123` — change it in **Settings → My account**.

## Project Structure
```
app.py  models.py  seed.py
routes/     auth.py  billing.py  dashboard.py  orders.py  pages.py  products.py  reports.py  stock.py  ui.py
templates/  base.html  dashboard.html  table.html  billing.html  invoice.html  reports.html  settings.html  login.html
static/js/  app.js
```

## Team & Contributions
See [CONTRIBUTING.md](CONTRIBUTING.md) for the team, assigned tracks, branches and workflow.
