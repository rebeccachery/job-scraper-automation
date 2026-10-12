import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from scraper.models import Job


def format_digest(jobs: list[Job]) -> str:
    """Builds a plain-text digest of job postings."""
    if not jobs:
        return "No matching jobs found."

    lines = []
    for job in jobs:
        lines.append(f"{job.title} @ {job.company}\n  Location: {job.location}\n  {job.url}\n")
    return "\n".join(lines)


def send_email_digest(jobs: list[Job], to_address: str) -> bool:
    """Sends a plain-text digest of job postings via SMTP.

    Requires SMTP_HOST, SMTP_PORT, SMTP_USERNAME, and SMTP_PASSWORD to be set
    as environment variables. Returns False instead of raising if credentials
    are missing, so the scraper can run without notifications configured.
    """
    host = os.environ.get("SMTP_HOST")
    port = os.environ.get("SMTP_PORT")
    username = os.environ.get("SMTP_USERNAME")
    password = os.environ.get("SMTP_PASSWORD")

    if host is None or port is None or username is None or password is None:
        print("[email_notifier] SMTP credentials not configured; skipping email.")
        return False

    message = MIMEMultipart()
    message["From"] = username
    message["To"] = to_address
    message["Subject"] = f"Job digest: {len(jobs)} matching postings"
    message.attach(MIMEText(format_digest(jobs), "plain"))

    try:
        with smtplib.SMTP(host, int(port)) as server:
            server.starttls()
            server.login(username, password)
            server.sendmail(username, to_address, message.as_string())
    except smtplib.SMTPException as e:
        print(f"[email_notifier] Failed to send email: {e}")
        return False

    print(f"[email_notifier] Sent digest to {to_address}")
    return True
