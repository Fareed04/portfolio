<img align="right" src="home/static/home/profile.jpeg" alt="Fareed Ologundudu" width="145">

# Fareed Ologundudu

I build Python and Django applications that help teams manage bookings, process invoices and track work. This is my personal portfolio, where I share those projects and the data analysis behind some of my favourite questions, including which chess openings I should practise next.

**[Visit my portfolio](https://fareed04.pythonanywhere.com/)** · [Browse all 12 projects](https://fareed04.pythonanywhere.com/#projects) · [View my CV](home/static/home/Fareed_Ologundudu_CV.pdf) · [LinkedIn](https://linkedin.com/in/fareed-ologundudu-129506249)

<br clear="right">

## Selected projects

| Project | What I explored |
| --- | --- |
| [Fleet Booking System](https://fareed04.pythonanywhere.com/project/8/) | How can a team tell whether a car is free for an entire trip? Try the availability checker below. |
| [ProcEasy](https://fareed04.pythonanywhere.com/project/9/) | A Chrome extension sends invoices to Django and Gemini, then lets a procurement officer review extracted fields before entering them into an ERP. |
| [E-Commerce Logistics Analysis](https://fareed04.pythonanywhere.com/project/2/) | I compared over 100,000 records and found that late orders had 12% higher freight costs and 40% lower satisfaction scores. |
| [Chess.com Performance Analysis](https://fareed04.pythonanywhere.com/project/6/) | I analysed 3,254 of my rated games. Playing Black against the Queen’s Gambit, I won just 39.5% of the time. |
| [Road to 2000](https://fareed04.pythonanywhere.com/project/12/) | That chess analysis inspired a training prototype that pairs opening trends with tactical puzzles and AI coaching. Some statistics are simulated. |

## Try the booking demo

Two cars have overlapping reservations. Can either one take a half-hour trip?

| Morning schedule | 09:00–10:00 | 10:00–11:00 | 11:00–12:00 |
| --- | :---: | :---: | :---: |
| Car A | Reserved | Reserved | **Free** |
| Car B | **Free** | Reserved | Reserved |

[Check 10:30–11:00](https://fareed04.pythonanywhere.com/project/8/?start=630&end=660#availability) and both cars are busy. [Move the trip to 11:00–11:30](https://fareed04.pythonanywhere.com/project/8/?start=660&end=690#availability) and Car A is available. A new trip can start the minute the previous one ends.

The [Django form](home/booking_demo.py) checks fictional reservations and saves nothing.

## About this repository

This repository contains the portfolio website and its embedded demo. The project pages describe the individual applications and analyses, with links to source code where available.

Django 6 renders the pages on the server. JavaScript handles project filtering and animation. The CSS and JavaScript run directly in the browser, so there’s no frontend build step.

### Run locally

From the repository root, create a virtual environment with Python 3.13.

```sh
python -m venv .venv
```

Activate it with `.\.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS or Linux. Then run

```sh
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 127.0.0.1:8000 --insecure
```

Open [localhost](http://127.0.0.1:8000/). The project keeps `DEBUG=False`, so the development server needs `--insecure` to serve static files locally. Use this flag only for local development. Set `DJANGO_SECRET_KEY` if you want sessions to survive restarts.

### Add a case study

1. Add a project to [engineering.py](home/engineering.py) or [content.py](home/content.py). Give it a unique numeric ID and preserve existing IDs so published links keep working.
2. Match its `diagram` value to a template in [diagrams/](home/templates/home/diagrams/).
3. Check the homepage filter and project detail page, then run the checks below.

```sh
python manage.py test
python manage.py makemigrations --check --dry-run
```

[GitHub Actions](.github/workflows/check.yml) also checks JavaScript syntax, static file collection and production settings.

<details>
<summary>Deploy to PythonAnywhere</summary>

Back up the database, WSGI file and static file mapping before updating. Use a fresh checkout and Python 3.13 virtual environment to avoid losing previously tracked data. Keep the database and secrets out of version control.

1. Install the dependencies from `requirements.txt`.
2. Set `DJANGO_ENV=production` and the same newly generated `DJANGO_SECRET_KEY` in the management shell and the Web tab’s WSGI environment before Django loads its settings.
3. Run `python manage.py check --deploy`, `python manage.py migrate` and `python manage.py collectstatic --noinput`.
4. Configure WSGI to use `portfolio.settings` and map `/static/` to the new checkout’s collected `static/` directory. Confirm HTTPS handling before enabling traffic.
5. Reload the app and check the homepage, project pages, booking demo and CV. If verification fails, restore the previous WSGI configuration, environment and static mapping.

</details>

## GitHub activity

Run `python manage.py refresh_github` once at deployment. GitHub Actions requests the public /github-activity/ summary every six hours. The endpoint refreshes snapshots older than three hours and throttles repeated attempts. Use a public-only GitHub token in the
`GITHUB_TOKEN` environment variable for GraphQL. Without it the command parses
the public GitHub calendar, which depends on GitHub's HTML structure.
Recent push links are limited to repositories already featured publicly.

The command replaces the ignored local snapshot only after validating 365
days. Django caches the summary for an hour and detects new files immediately.
The homepage never contacts GitHub. A missing snapshot shows a profile link.
Streaks use UTC and allow the current day to finish before counting a gap.
