# NexPlumb - Django Scaffold (Prototype)

This repository is a scaffold/prototype for **NexPlumb** — a plumbing marketplace platform.
It includes a Django project layout with multiple apps and responsive templates, and UI features you requested:
- Landing page (no navbar) for guests
- Authenticated dashboard with sidebar (searchable nav items) + toggle (expand/collapse)
- Cursor animation (circle follows cursor)
- Sidebar search that filters nav items
- Profile name + avatar in top-right
- Sample static files (Tailwind-like classes with plain CSS), and simple animations

**Important:** This is a scaffold and **not** a production-ready system. Several features are implemented as placeholders:
- Real-time chat: scaffolded; requires Django Channels + Redis + further code.
- Payments/Escrow: placeholder models; integrate Stripe/Flutterwave/etc to enable.
- Maps: frontend integration (Leaflet) stubbed; API keys/config required.
- Celery schedule tasks (reminders) not configured.

## How to use
1. Create a virtualenv: `python -m venv venv && source venv/bin/activate`
2. Install requirements: `pip install -r requirements.txt`
3. Update `nexplumb/settings.py` (SECRET_KEY, DEBUG, ALLOWED_HOSTS, DATABASES)
4. Run migrations: `python manage.py migrate`
5. Create superuser: `python manage.py createsuperuser`
6. Run dev server: `python manage.py runserver`
7. For Channels/WebSockets and async features, follow comments in files to configure Redis and Daphne/ASGI.

## What is included
- Project: `nexplumb/`
- Apps: users, services, bookings, projects, chat, payments, reviews, notifications, maps, monitoring, content
- Templates: landing page, dashboard base, sample pages
- Static: css, js with cursor animation and sidebar logic
- `example_data/` contains sample fixtures (optional)

Please read inline TODOs in files for next steps to enable real features (chat, payments, maps, celery).

