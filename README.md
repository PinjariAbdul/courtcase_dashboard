# Court-Data Fetcher & Mini-Dashboard (Django)

## Target Court (declare here)
Example used during development: **Andhra Pradesh — Kurnool District Court via eCourts district portal**
(Replace this line with the exact court+URL you used in testing.)

## What this project does
- Accepts Case Type, Case Number, Filing Year.
- Loads the court search page, displays CAPTCHA to the user, accepts CAPTCHA input.
- Submits the query and parses:
  - Parties' names
  - Filing date & Next hearing (heuristic parsing)
  - Order/judgment PDF links (shows most recent found)
- Logs every query + raw response in SQLite.

## Run locally (Linux / Windows with Python 3.10+)
1. Clone repo
2. Create virtualenv & install
3.Migrate db
4.runserver
5. Open `http://127.0.0.1:8000/` — the page loads a CAPTCHA image; type case details + captcha and submit.

## CAPTCHA strategy (documented)
- **Manual** (used here): we fetch the CAPTCHA image server-side and show it in the form. The user types the text. This is reproducible and legal for demo purposes.
- Alternative documented approaches (not implemented): use a paid CAPTCHA solving service (2Captcha/AntiCaptcha) — requires API key and consent.

## Notes / How to adapt
- The scraping selectors (in `cases/scraper.py`) are **placeholders** and must be tuned to the exact court portal HTML you select. Inspect the result page to find the correct CSS/XPath selectors for parties, date fields and PDF links.
- For production demos, set `DEBUG=False` and set `DJANGO_SECRET_KEY` via environment variables.

## Deliverables
- GitHub repo with MIT license
- Short demo video (≤ 5 min) showing:
- Start server
- Enter case details, solve CAPTCHA
- Show parsed metadata and PDF link
