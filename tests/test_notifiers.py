import os
import unittest
from unittest.mock import patch

from automation.email_notifier import format_digest, send_email_digest
from automation.sms_notifier import format_summary, send_sms_summary
from scraper.models import Job

JOBS = [
    Job(title="AI/ML Engineer", company="ExampleCorp", location="Remote", url="https://example.com/1"),
    Job(title="Forward Deployed Engineer", company="OtherCorp", location="NYC", url="https://example.com/2"),
]


class TestEmailNotifier(unittest.TestCase):
    def test_format_digest_empty(self):
        self.assertEqual(format_digest([]), "No matching jobs found.")

    def test_format_digest_includes_job_fields(self):
        digest = format_digest(JOBS)
        self.assertIn("AI/ML Engineer", digest)
        self.assertIn("ExampleCorp", digest)

    def test_send_email_digest_without_credentials(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(send_email_digest(JOBS, "someone@example.com"))


class TestSmsNotifier(unittest.TestCase):
    def test_format_summary_empty(self):
        self.assertEqual(format_summary([]), "No matching jobs found.")

    def test_format_summary_truncates(self):
        summary = format_summary(JOBS, limit=1)
        self.assertIn("AI/ML Engineer", summary)
        self.assertIn("and 1 more", summary)

    def test_send_sms_summary_without_credentials(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(send_sms_summary(JOBS, "+15555550123"))


if __name__ == "__main__":
    unittest.main()
