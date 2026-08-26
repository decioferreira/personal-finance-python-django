# Personal Finance

An open-source, privacy-focused personal finance web application, built as a
straightforward Django monolith. This repository is also a deliberate
exercise in professional Python/Django practice: test-driven development,
Django conventions, and responsible AI-assisted development.

## Vision

This project aims to become an open-source, privacy-focused personal
financial intelligence platform.

Future capabilities may include:

- AI-powered financial analysis
- MCP integration
- AI evaluations
- forecasting
- receipt processing
- bank synchronization
- mobile applications
- local/private AI
- hosted SaaS

**None of the above is implemented yet.** These are explicitly future
functionality, listed here so the direction is clear - see [Current
limitations](#current-limitations) for what actually exists today.

## Current MVP scope

The current milestone (Milestone 1) lets a user:

- register an account, log in, and log out
- create spending categories (e.g. Food, Transport)
- record, edit, and delete spending entries (date, amount, description,
  category)
- view a monthly dashboard: income, total spending, remaining balance, and a
  spending-by-category breakdown table, navigable month to month

All financial data is scoped to the logged-in user and enforced at the query
level (not just hidden in the UI) - see [`finance/views.py`](finance/views.py)
for the ownership pattern used throughout.

Not yet implemented (intentionally deferred): the dashboard pie chart, a
user-facing form for monthly income (currently set via Django admin), and
everything under [Vision](#vision) above.

## Technology stack

- Python 3.12, Django 6.1
- SQLite (development database)
- Django templates, Tailwind CSS (via `django-tailwind`, standalone CLI - no
  Node.js required) and `django-widget-tweaks` for styling form widgets
- pytest + pytest-django for testing
- Ruff for linting and formatting

Deliberately **not** used yet: Django REST Framework, Celery, Redis,
PostgreSQL, Docker, React/Next.js. These may be introduced later, but only
when a concrete requirement calls for them.

## Local setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements/dev.txt

cp .env.example .env   # then edit values as needed; see note below

python manage.py migrate
python manage.py createsuperuser   # optional, for /admin/
python manage.py tailwind build    # compiles theme/static/css/dist/styles.css
```

`config/settings.py` reads `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, and
`DJANGO_ALLOWED_HOSTS` from the environment (with safe local-dev defaults if
unset). Nothing auto-loads `.env` yet - either `export $(cat .env | xargs)`
before running commands, or set the variables another way (e.g. direnv).

## Running the development server

```bash
source .venv/bin/activate
python manage.py runserver
```

Visit `http://127.0.0.1:8000/register/` to create an account, or
`http://127.0.0.1:8000/admin/` (with a superuser) to inspect data directly.

While editing templates, run `python manage.py tailwind start` in a separate
terminal to rebuild `theme/static/css/dist/styles.css` on every change
(the compiled CSS is gitignored and must be rebuilt locally).

## Running tests

```bash
source .venv/bin/activate
python -m pytest
```

Linting and formatting:

```bash
ruff check .
ruff format .
```

## Project structure

```
personal-finance-python-django/
├── manage.py
├── config/                  # project settings, root URLconf
├── finance/                 # the one domain app
│   ├── migrations/
│   ├── templates/
│   │   ├── base.html
│   │   ├── registration/    # login, register (Django's expected location)
│   │   └── finance/         # category/spending/dashboard templates
│   ├── tests/                # one file per model/form/view under test
│   ├── admin.py
│   ├── forms.py
│   ├── models.py             # Category, SpendingEntry, MonthlyIncome
│   ├── services.py           # monthly aggregation queries (spend/income/remaining)
│   ├── urls.py
│   └── views.py
├── theme/                   # django-tailwind app: Tailwind source/build output
│   └── static_src/src/styles.css
├── requirements/
│   ├── base.txt
│   └── dev.txt               # -r base.txt, plus pytest/pytest-django/ruff
├── .env.example
└── pyproject.toml            # pytest-django + Ruff config
```

A single `finance` app holds the whole domain for now; Django's built-in
`django.contrib.auth` provides authentication (login/logout/registration
reuses `UserCreationForm`). No `accounts`, `core`, or `api` app has been
split out - there's no concrete need for the separation yet.

## Current limitations

- No user-facing way to set monthly income (use `/admin/` for now)
- No pie chart yet - the dashboard exposes category totals as data
  (`category_totals` in the view context), but nothing renders them
  visually yet
- No password reset flow (Django's URLs are wired up under `/accounts/`,
  but the required email backend/templates aren't configured)
- SQLite only; no production deployment configuration
- No API layer - everything is server-rendered Django templates

## Future roadmap

Immediate next milestone: monthly income entry form, and the dashboard pie
chart driven by the `category_totals` data the backend already computes and
tests (see [`finance/services.py`](finance/services.py)).

Beyond that, roughly in order of likely relevance: forecasting, receipt
processing, bank synchronization, then the larger AI/MCP/mobile/SaaS vision
described above - each to be scoped and built deliberately when there's a
concrete requirement, not preemptively.
