# FinWise AI — Django Starter Implementation

This is a runnable MVP foundation for FinWise AI. It includes authentication, dashboard, income/expense transactions, budgets, debt records/payments, savings goals, reminders, CSV export, and an optional OpenAI-powered assistant.

## Requirements
- Python 3.12+
- MySQL 8+ (optional for local quick start; SQLite is used if DB_NAME is not set)

## Setup (Windows / XAMPP or local Python)
1. Extract the ZIP.
2. Open a terminal in the `finwise_ai` folder.
3. Create and activate a virtual environment:
   `py -m venv venv`
   `venv\\Scripts\\activate`
4. Install packages:
   `pip install -r requirements.txt`
5. Copy `.env.example` to `.env`.
6. For MySQL, create a database named `finwise_db`, set DB_NAME and credentials in `.env`, and ensure `mysqlclient` installs successfully. Leave DB_NAME blank to use SQLite for a quick test.
7. Run:
   `python manage.py migrate`
   `python manage.py createsuperuser`
   `python manage.py runserver`
8. Visit `http://127.0.0.1:8000/`.

## AI setup
Set `OPENAI_API_KEY` and optionally `OPENAI_MODEL` in `.env`, then restart the server. Without a key, the assistant displays a configuration message and a locally calculated balance.

## Important limitations
This is a functional starter/MVP, not a completed regulated fintech product. It does not connect to banks, process payments, scan receipts, send email/SMS notifications, or provide professional financial advice. Budget and savings records can be created; contribution workflows, editing interfaces, richer recurring schedules, and PDF reports are planned extensions. Before public deployment, configure HTTPS, production secrets, secure cookies, backups, logging, rate limits, and a production database. Do not use DEBUG=True in production.

## Project structure
- `config/` Django project settings and URLs
- `finance/` models, forms, views, services, and admin
- `templates/finance/` page templates
- `static/finance/` responsive styles
