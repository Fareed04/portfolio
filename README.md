# Fareed Ologundudu | Python backend engineering

Django portfolio covering business automation, AI integration and analytics.
[Portfolio website](https://fareed04.pythonanywhere.com/)

## Run locally

Use Python 3.13. Create and activate a virtual environment, then run

```sh
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 127.0.0.1:8000 --insecure
```

Open http://127.0.0.1:8000/. The local-only flag serves assets with debug disabled.
Set DJANGO_SECRET_KEY for persistent development sessions, otherwise the key changes at restart.

## Design

- home/engineering.py and home/content.py hold case studies. Preserve existing numeric IDs when adding projects.
- Each diagram has a matching template in home/templates/home/diagrams.
- home/booking_demo.py validates fictional booking windows without storing submissions.
- CSS, JavaScript and the public CV live in home/static/home. No frontend build is required.

## Verification

Run python manage.py test and python manage.py makemigrations --check --dry-run.
GitHub Actions also checks JavaScript syntax, static collection and deployment settings.

## PythonAnywhere release

Use a fresh checkout, virtual environment and static directory. Back up the existing database,
WSGI file and static mapping first. A pull into an old checkout can remove previously tracked data.
Keep the database and secrets outside version control.

1. Install requirements in a Python 3.13 environment. Configure DJANGO_ENV=production and a newly generated DJANGO_SECRET_KEY in both the management shell and the Web tab WSGI environment before Django imports settings.
2. Run python manage.py check --deploy, migrate and collectstatic --noinput with manage.py.
3. Point the WSGI application at portfolio.settings and map /static/ to the new static directory. Confirm HTTPS handling before enabling traffic.
4. Reload and verify the homepage, project pages, booking form and PDF. Restore the previous WSGI, environment and static mapping if verification fails.
