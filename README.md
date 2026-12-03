# Chuochance rebuild

This is a clean Django foundation for the planned bursary management system. It intentionally contains no eligibility, scoring, award, guest-access, retention, or payment rules: those need approved policy decisions before implementation.

## Local setup

Use Python 3.13 or another version supported by the selected Django release. This project pins Django 5.2 LTS for compatibility with MySQL 8.0. Django 5.2 supports MySQL 8.0.11 or newer and uses the `mysqlclient` driver.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py manage.py migrate
py manage.py runserver
```

Create a UTF-8 database and a dedicated MySQL account for the application. For example, in the MySQL client:

```sql
CREATE DATABASE chuochance CHARACTER SET utf8mb4;
CREATE USER 'chuochance_app'@'localhost' IDENTIFIED BY 'set-a-private-password';
GRANT ALL PRIVILEGES ON chuochance.* TO 'chuochance_app'@'localhost';
```

Set `DJANGO_DB_NAME`, `DJANGO_DB_USER`, `DJANGO_DB_PASSWORD`, `DJANGO_DB_HOST`, and `DJANGO_DB_PORT` in the environment. The defaults target a local MySQL server on `127.0.0.1:3306` and database `chuochance`. Do not put real credentials in source control. Ensure the MySQL server uses InnoDB and has timezone tables loaded for Django's timezone support.

For deployment, set `DJANGO_DEBUG=false`, a unique `DJANGO_SECRET_KEY`, and an explicit comma-separated `DJANGO_ALLOWED_HOSTS`. Review proxy, HTTPS, database, static file, backup, logging, and restore configuration against the deployment environment before release.

## Current delivery state

- Phase 0: discovery questions and unresolved policy approvals are recorded in [the discovery register](docs/discovery-register.md).
- Phase 1: product journeys, permission scope, threat review, data model, and migration design remain to be validated with stakeholders.
- Phase 2: minimal Django project scaffold is in place; database hosting, deployment, CI, secret management, logging, and backup/restore are not configured.

The project uses Django 5.2.20 LTS, the current 5.2 security release, because Django 6.1 requires MySQL 8.4 or newer. Recheck compatibility before changing the database or framework version.
