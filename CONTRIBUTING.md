# Contributing & Team Work Division

Each member owns one track and works on their own branch. Never push directly to `main` — open a Pull Request.

## Team & Assigned Tracks

| Member | GitHub | Branch | Track & Owned Files |
|---|---|---|---|
| Member 1 | `@Manish9620` | `feat/database-and-auth` | **Database, App Core & Login** — `models.py`, `seed.py`, `app.py`, `routes/auth.py`, `templates/login.html`, `requirements.txt` |
| Member 2 | `@abburiyamini1507-create` | `feat/inventory-api` | **Products, Orders, Stock & Masters** — `routes/products.py`, `routes/orders.py`, `routes/stock.py`, `routes/pages.py` (categories, suppliers, customers, settings) |
| Member 3 | `@mshahidafnan99-cmyk` | `feat/billing-and-reports` | **Billing & Sales Analytics** — `routes/billing.py`, `routes/reports.py`, `templates/billing.html`, `templates/invoice.html`, `templates/reports.html` |
| Member 4 | `@Soumyans184-sudo` | `feat/frontend-dashboard` | **Frontend Core, Dashboard & Docs** — `templates/base.html`, `templates/dashboard.html`, `templates/table.html`, `templates/settings.html`, `static/js/app.js`, `routes/dashboard.py`, `routes/ui.py`, `README.md` |

Need to change a file owned by someone else (for example a new column in `models.py`)? Ask the owner or mention them in your Pull Request.

## Workflow

```bash
git clone https://github.com/<owner>/<repo>.git
cd <repo>
git checkout feat/your-branch        # your assigned branch
# ...make changes...
git add .
git commit -m "feat: short description"
git push -u origin feat/your-branch
```
Then open a **Pull Request** on GitHub from your branch into `main`. Another member reviews it before merging.

Keep your branch up to date: `git pull origin main` (resolve conflicts, then commit).

## Commit message style
`feat:` new feature · `fix:` bug fix · `docs:` documentation · `style:` UI/CSS only · `refactor:` code cleanup

## Rules
- Run the app and click through your pages before opening a PR.
- Never commit `.env`, `venv/` or `instance/` (the database). They are in `.gitignore`.
- Small, frequent commits are better than one huge commit.
