import os
import unittest
from unittest.mock import Mock, patch

import requests

from scraper.job_scraper import JobScraper
from scraper.models import Job

GREENHOUSE_RESPONSE = {
    "jobs": [
        {
            "title": "Software Engineer",
            "location": {"name": "New York, NY"},
            "updated_at": "2026-01-01T00:00:00Z",
            "content": "Build things.",
            "absolute_url": "https://example.com/job/1",
        }
    ]
}

LEVER_RESPONSE = [
    {
        "text": "Forward Deployed Engineer",
        "categories": {"location": "Remote", "commitment": "Full-time"},
        "createdAt": 1700000000000,
        "descriptionPlain": "Work directly with customers.",
        "hostedUrl": "https://example.com/job/2",
    }
]


class TestJobScraper(unittest.TestCase):
    def setUp(self):
        self.scraper = JobScraper(companies=["examplecorp"], max_jobs=10)

    @patch("scraper.job_scraper.requests.get")
    def test_scrape_jobs_normalizes_both_sources(self, mock_get):
        def fake_get(url, timeout):
            response = Mock()
            response.raise_for_status.return_value = None
            if "greenhouse" in url:
                response.json.return_value = GREENHOUSE_RESPONSE
            else:
                response.json.return_value = LEVER_RESPONSE
            return response

        mock_get.side_effect = fake_get

        self.scraper.scrape_jobs()

        self.assertEqual(len(self.scraper.jobs), 2)
        for job in self.scraper.jobs:
            self.assertIsInstance(job, Job)
            self.assertTrue(job.title)
            self.assertEqual(job.company, "examplecorp")

    @patch("scraper.job_scraper.requests.get")
    def test_scrape_jobs_handles_request_failure(self, mock_get):
        """A failed request for one source should not raise or block the others."""
        mock_get.side_effect = requests.exceptions.ConnectionError("boom")

        self.scraper.scrape_jobs()

        self.assertEqual(self.scraper.jobs, [])

    def test_save_to_csv(self):
        self.scraper.jobs = [
            Job(
                title="Software Engineer",
                company="ExampleCorp",
                location="Remote",
                posted_date="2026-01-01",
                experience="Not listed",
                description="Build things.",
            )
        ]

        self.scraper.save_to_csv(filename="data/test_jobs.csv")

        self.assertTrue(os.path.exists("data/test_jobs.csv"))
        with open("data/test_jobs.csv") as f:
            lines = f.readlines()
        self.assertGreater(len(lines), 1, "CSV file is empty")
        self.assertIn("Job Title", lines[0])

    def tearDown(self):
        if os.path.exists("data/test_jobs.csv"):
            os.remove("data/test_jobs.csv")


if __name__ == "__main__":
    unittest.main()
