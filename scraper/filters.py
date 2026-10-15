
from scraper.models import Job


class JobFilters:
    def __init__(
        self,
        experience: str | None = None,
        location: str | None = None,
        job_title: str | None = None,
    ):
        self.experience = experience
        self.location = location
        self.job_title = job_title

    def apply_filters(self, job_listings: list[Job]) -> list[Job]:
        """Apply all active filters to the job listings."""
        filtered_jobs = job_listings

        if self.job_title:
            filtered_jobs = self.filter_by_job_title(filtered_jobs)
        if self.location:
            filtered_jobs = self.filter_by_location(filtered_jobs)
        if self.experience:
            filtered_jobs = self.filter_by_experience(filtered_jobs)

        return filtered_jobs

    def filter_by_job_title(self, job_listings: list[Job]) -> list[Job]:
        """Filter jobs by job title."""
        assert self.job_title is not None
        return [job for job in job_listings if self.job_title.lower() in job.title.lower()]

    def filter_by_location(self, job_listings: list[Job]) -> list[Job]:
        """Filter jobs by location."""
        assert self.location is not None
        return [job for job in job_listings if self.location.lower() in job.location.lower()]

    def filter_by_experience(self, job_listings: list[Job]) -> list[Job]:
        """Filter jobs by experience requirement."""
        assert self.experience is not None
        return [job for job in job_listings if self.experience.lower() in job.experience.lower()]
