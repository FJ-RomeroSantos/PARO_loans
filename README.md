# PARO – Loan Calculator & Application System

PARO is a web application where users calculate a loan, submit an application and follow its status. Administrators review the applications and approve or reject them.

**Live app:** https://paro-loans.onrender.com

> The first visit can take about a minute, because the free server sleeps when nobody uses it.

## Tech stack

- **Backend:** Python, Flask, Flask-Login, Flask-WTF (CSRF protection)
- **Database:** SQLite with Flask-SQLAlchemy
- **Frontend:** Jinja templates, Bootstrap 5, a small JavaScript file for the calculator preview
- **Tests:** pytest
- **Deployment:** Render with Gunicorn

The app is a monolith: Flask serves the pages with Jinja templates, so there is no separate frontend.

## How to run it

You need Python 3.10 or newer.

```bash
git clone https://github.com/FJ-RomeroSantos/PARO_loans.git
cd PARO_loans
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5001. The database (`instance/paro.db`), the demo accounts and the loan types are created automatically the first time.

### Demo accounts

| Role  | Username | Password |
|-------|----------|----------|
| Admin | admin    | admin123 |
| User  | user     | user123  |

These accounts are public and exist only for the demo.

### Run the tests

```bash
python -m pytest
```

The tests cover registration, login, the loan formula, the validation of applications and the admin permissions. They use a temporary database, so they never touch your local data.

## Improvements over the first version

The first version was a static site that kept its data in the browser. These are the limitations we fixed:

| # | Before | Now |
|---|--------|-----|
| 1 | Passwords were stored in plain text in a public JSON file and in the browser | Only a password hash is stored in the database |
| 2 | Users and applications lived in each browser's `localStorage`, so the admin could not see applications made on another computer | Everything is stored in one shared SQLite database |
| 3 | The admin role was saved in the browser, where anyone could change it | The server checks the role on every admin request and answers 403 to other users |
| 4 | The calculator was open without logging in | All pages except login and registration require a session |
| 5 | The payment was calculated only in the browser, so it could be altered | The server validates the limits and calculates the payment again before saving |
| 6 | Applicants could not see what happened with their application | The new "My applications" page shows the status |

## Project structure

```
app.py          Creates the Flask app and the demo data
extensions.py   Database, login manager and CSRF protection
models.py       Tables: User, LoanType, Application
decorators.py   admin_required, which protects the admin pages
auth.py         Login, registration, logout and home
loans.py        Calculator, application form and "My applications"
admin.py        Admin panel
templates/      HTML pages (Jinja)
static/         CSS and JavaScript
data/           Loan types used to fill the database
tests/          pytest tests
docs/, report/  Style guide, personas, journey map and report of the first version
```

## Routes

| Method | URL | Access | Purpose |
|--------|-----|--------|---------|
| GET, POST | `/` | Public | Login |
| GET, POST | `/register` | Public | Create an account (always a regular user) |
| POST | `/logout` | Logged in | Log out |
| GET | `/home` | Logged in | Home page |
| GET | `/calculator` | Logged in | Loan calculator |
| GET, POST | `/request` | Logged in | Review the loan and apply |
| GET | `/my-applications` | Logged in | Status of your own applications |
| GET | `/admin` | Admin | List and filter applications |
| POST | `/admin/<id>/status` | Admin | Approve or reject |

## Deployment

The app runs on Render as a Python web service:

- **Build command:** `pip install -r requirements.txt`
- **Start command:** `gunicorn --workers 1 "app:create_app()"`
- **Environment variable:** `SECRET_KEY`, a long random value

## Known limitations

- On Render's free plan the SQLite file is deleted when the service restarts, redeploys or sleeps after 15 minutes without visits. The demo accounts and loan types are created again, but new users and applications are lost. A hosted PostgreSQL database would fix this.
- There are no email notifications or password recovery.
- Rates and data are fictional.

## Team

**Final project (backend)**

- Angel: added the backend (authentication, loans and admin panel), ran the tests and deployed the app.

**First version (static site):** Javier (project lead, admin panel), Angel (authentication), Emiliano (home and UI), Alejandra (calculator), Adrian (applications).

**AI assistance:** most of the backend code, tests and documentation was generated with Claude, an AI assistant.
