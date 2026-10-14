# job-scraper-automation

A job-search tool: pulls open roles from company job boards, filters them against a target profile, and optionally sends a digest by email or SMS.

## Why this shape

The original version scraped LinkedIn directly with Playwright, which violates LinkedIn's Terms of Service and relied on brittle, unauthenticated browser automation that breaks on every markup change. This version instead pulls from the public, documented JSON APIs that Greenhouse and Lever expose for any company using their hosted job boards — no scraping, no authentication, no ToS risk.

## How it works

1. `scraper/job_scraper.py` fetches postings for a configurable list of companies from the Greenhouse and Lever public APIs and normalizes them into a `Job` model (`scraper/models.py`, a Pydantic schema).
2. `scraper/filters.py` filters the normalized postings by title, location, and experience.
3. `automation/email_notifier.py` and `automation/sms_notifier.py` optionally send a digest of the filtered results via SMTP / Twilio, if credentials are configured as environment variables. Without credentials, they log and no-op instead of failing.
4. `dashboard/` is a small static Next.js site that displays the results. A scheduled GitHub Action (`.github/workflows/update-dashboard.yml`) runs the scraper daily, writes a JSON snapshot to `dashboard/public/jobs.json`, and commits it if it changed — pushing to `main` is what triggers a redeploy on Vercel. No API route, no database: the dashboard just reads whatever was last committed. See `dashboard/README.md`.

## Running it

```bash
pip install -r requirements.txt
python main.py --job-title "Forward Deployed Engineer"
```

CLI flags (`--companies`, `--job-title`, `--job-location`, `--out`, `--dashboard-out`) override the defaults in `config.py` / environment variables. Pass `--dashboard-out dashboard/public/jobs.json` to also write the JSON snapshot the dashboard reads. Copy `.env.example` to `.env` to set defaults locally:

- `COMPANIES` — comma-separated Greenhouse/Lever board slugs
- `JOB_TITLE`, `JOB_LOCATION`, `MAX_JOBS_PER_SOURCE` — fetch/filter defaults
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `NOTIFY_EMAIL` — enable the email digest
- `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_NUMBER`, `NOTIFY_SMS` — enable the SMS summary

## Development

```bash
pip install -r requirements-dev.txt
ruff check .      # lint
mypy .            # type check
pytest tests/ -v  # test
```

CI (`.github/workflows/ci.yml`) runs all three across Python 3.10–3.13 on every push and PR.

## Docker

```bash
docker build -t job-scraper-automation .
docker run --env-file .env job-scraper-automation
```
