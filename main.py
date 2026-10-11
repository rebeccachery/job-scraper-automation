import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

from automation.email_notifier import send_email_digest
from automation.sms_notifier import send_sms_summary
from config import Settings
from scraper.filters import JobFilters
from scraper.job_scraper import JobScraper
from scraper.models import Job


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fetch, filter, and optionally notify about open job postings."
    )
    parser.add_argument("--companies", help="Comma-separated Greenhouse/Lever board slugs")
    parser.add_argument("--job-title", help="Title substring to filter on")
    parser.add_argument("--job-location", help="Location substring to filter on")
    parser.add_argument("--out", default="data/filtered_jobs.csv", help="CSV output path")
    parser.add_argument(
        "--dashboard-out",
        help="Optional path to also write a JSON snapshot for the dashboard "
        "(e.g. dashboard/public/jobs.json)",
    )
    return parser.parse_args()


def write_dashboard_json(
    jobs: list[Job],
    path: str,
    *,
    job_title: str | None,
    job_location: str | None,
    companies: list[str],
) -> None:
    """Writes a JSON snapshot the Next.js dashboard reads at build time.

    Committing this file and letting Vercel redeploy on push is the whole
    "cron + JSON" pipeline: a scheduled GitHub Action runs this, commits the
    snapshot if it changed, and the dashboard is just a static reader of
    whatever was last committed — no database, no server-side fetching.
    """
    Path(path).parent.mkdir(parents=True, exist_ok=True)

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "job_title": job_title,
        "job_location": job_location,
        "companies": companies,
        "jobs": [job.model_dump(by_alias=True) for job in jobs],
    }
    Path(path).write_text(json.dumps(payload, indent=2))
    print(f"Wrote dashboard snapshot ({len(jobs)} jobs) to {path}")


def main() -> None:
    load_dotenv()
    settings = Settings()
    args = parse_args()

    companies = [c.strip() for c in args.companies.split(",")] if args.companies else settings.companies_list
    job_title = args.job_title or settings.job_title
    job_location = args.job_location or settings.job_location

    scraper = JobScraper(
        companies=companies,
        job_title=job_title,
        location=job_location,
        max_jobs=settings.max_jobs_per_source,
    )
    scraper.scrape_jobs()

    filters = JobFilters(job_title=job_title, location=job_location)
    filtered_jobs = filters.apply_filters(scraper.jobs)

    scraper.jobs = filtered_jobs
    scraper.save_to_csv(args.out)
    print(f"Saved {len(filtered_jobs)} filtered jobs to {args.out}")

    if args.dashboard_out:
        write_dashboard_json(
            filtered_jobs,
            args.dashboard_out,
            job_title=job_title,
            job_location=job_location,
            companies=companies,
        )

    if settings.notify_email:
        send_email_digest(filtered_jobs, settings.notify_email)
    if settings.notify_sms:
        send_sms_summary(filtered_jobs, settings.notify_sms)


if __name__ == "__main__":
    main()
