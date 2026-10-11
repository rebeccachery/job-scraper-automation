import os
import time

import requests

from scraper.models import Job


class JobScraper:
    """Fetches job postings from public job-board APIs (Greenhouse, Lever).

    This previously scraped LinkedIn directly with Playwright, which violates
    LinkedIn's Terms of Service and relied on brittle, unauthenticated browser
    automation. Greenhouse and Lever instead expose public, documented JSON
    APIs for any company using their hosted job boards, so no scraping or
    authentication is required.
    """

    GREENHOUSE_URL = "https://boards-api.greenhouse.io/v1/boards/{company}/jobs?content=true"
    LEVER_URL = "https://api.lever.co/v0/postings/{company}?mode=json"

    def __init__(
        self,
        companies: list[str],
        job_title: str | None = None,
        location: str | None = None,
        max_jobs: int = 50,
        request_timeout: int = 10,
    ):
        self.companies = companies
        self.job_title = job_title
        self.location = location
        self.max_jobs = max_jobs
        self.request_timeout = request_timeout
        self.jobs: list[Job] = []

    def scrape_jobs(self) -> None:
        """Fetches postings for every configured company from Greenhouse and Lever.

        `max_jobs` caps how many postings are pulled per company, per source —
        not the total across all companies — so that filtering downstream
        (e.g. by title) still has a representative sample from every company
        instead of being starved by whichever company happens to list first
        and have the most postings.
        """
        for company in self.companies:
            self.jobs.extend(self._fetch_greenhouse(company))
            self.jobs.extend(self._fetch_lever(company))
            time.sleep(0.2)  # light self-throttling between companies

    def _fetch_greenhouse(self, company: str) -> list[Job]:
        url = self.GREENHOUSE_URL.format(company=company)
        try:
            response = requests.get(url, timeout=self.request_timeout)
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"[greenhouse] Could not fetch jobs for '{company}': {e}")
            return []

        postings = response.json().get("jobs", [])[: self.max_jobs]
        return [self._normalize_greenhouse(company, job) for job in postings]

    def _fetch_lever(self, company: str) -> list[Job]:
        url = self.LEVER_URL.format(company=company)
        try:
            response = requests.get(url, timeout=self.request_timeout)
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"[lever] Could not fetch jobs for '{company}': {e}")
            return []

        postings = response.json()
        if not isinstance(postings, list):
            return []
        return [self._normalize_lever(company, job) for job in postings[: self.max_jobs]]

    @staticmethod
    def _normalize_greenhouse(company: str, job: dict) -> Job:
        location = (job.get("location") or {}).get("name") or "Not listed"
        return Job(
            title=job.get("title", "Not listed"),
            company=company,
            location=location,
            posted_date=job.get("updated_at", "Not listed"),
            experience="Not listed",
            description=job.get("content", ""),
            source="greenhouse",
            url=job.get("absolute_url", ""),
        )

    @staticmethod
    def _normalize_lever(company: str, job: dict) -> Job:
        categories = job.get("categories") or {}
        return Job(
            title=job.get("text", "Not listed"),
            company=company,
            location=categories.get("location") or "Not listed",
            posted_date=str(job.get("createdAt", "Not listed")),
            experience=categories.get("commitment") or "Not listed",
            description=job.get("descriptionPlain", job.get("description", "")),
            source="lever",
            url=job.get("hostedUrl", ""),
        )

    def save_to_csv(self, filename: str = "data/jobs.csv") -> None:
        import pandas as pd

        directory = os.path.dirname(filename)
        if directory:
            os.makedirs(directory, exist_ok=True)

        df = pd.DataFrame([job.model_dump(by_alias=True) for job in self.jobs])
        df.to_csv(filename, index=False)
        print(f"Saved {len(self.jobs)} jobs to {filename}")


if __name__ == "__main__":
    scraper = JobScraper(companies=["stripe", "airbnb"], job_title="Software Engineer")
    scraper.scrape_jobs()
    scraper.save_to_csv()
