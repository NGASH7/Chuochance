# Chuochance rebuild

This is a clean Django foundation for the planned bursary management system. It intentionally contains no eligibility, scoring, award, guest-access, retention, or payment rules: those need approved policy decisions before implementation.

## Local setup

Use Python 3.13 or another version supported by the selected Django release.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py manage.py migrate
py manage.py runserver
```

The initial setup uses SQLite so the skeleton can run locally. Select PostgreSQL for any shared or production environment, and configure its connection values with `DJANGO_DB_ENGINE`, `DJANGO_DB_NAME`, `DJANGO_DB_USER`, `DJANGO_DB_PASSWORD`, `DJANGO_DB_HOST`, and `DJANGO_DB_PORT`. Do not put real credentials in source control.

For deployment, set `DJANGO_DEBUG=false`, a unique `DJANGO_SECRET_KEY`, and an explicit comma-separated `DJANGO_ALLOWED_HOSTS`. Review proxy, HTTPS, database, static file, backup, logging, and restore configuration against the deployment environment before release.

## Current delivery state

- Phase 0: discovery questions and unresolved policy approvals are recorded in [the discovery register](docs/discovery-register.md).
- Phase 1: product journeys, permission scope, threat review, data model, and migration design remain to be validated with stakeholders.
- Phase 2: minimal Django project scaffold is in place; database hosting, deployment, CI, secret management, logging, and backup/restore are not configured.

The plan's Django baseline was checked against the official release page on 3 December 2026; this scaffold pins Django 6.1.4. Recheck compatibility before adding dependencies or preparing a deployment.
