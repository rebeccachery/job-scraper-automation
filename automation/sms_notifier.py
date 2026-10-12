import os

from twilio.base.exceptions import TwilioRestException
from twilio.rest import Client

from scraper.models import Job


def format_summary(jobs: list[Job], limit: int = 3) -> str:
    """Builds a short SMS-friendly summary of the top matching jobs."""
    if not jobs:
        return "No matching jobs found."

    lines = [f"{len(jobs)} matching jobs found:"]
    for job in jobs[:limit]:
        lines.append(f"- {job.title} @ {job.company}")
    if len(jobs) > limit:
        lines.append(f"...and {len(jobs) - limit} more.")
    return "\n".join(lines)


def send_sms_summary(jobs: list[Job], to_number: str) -> bool:
    """Sends a short SMS summary of job postings via Twilio.

    Requires TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_FROM_NUMBER to
    be set as environment variables. Returns False instead of raising if
    credentials are missing, so the scraper can run without notifications
    configured.
    """
    account_sid = os.environ.get("TWILIO_ACCOUNT_SID")
    auth_token = os.environ.get("TWILIO_AUTH_TOKEN")
    from_number = os.environ.get("TWILIO_FROM_NUMBER")

    if account_sid is None or auth_token is None or from_number is None:
        print("[sms_notifier] Twilio credentials not configured; skipping SMS.")
        return False

    client = Client(account_sid, auth_token)
    try:
        client.messages.create(body=format_summary(jobs), from_=from_number, to=to_number)
    except TwilioRestException as e:
        print(f"[sms_notifier] Failed to send SMS: {e}")
        return False

    print(f"[sms_notifier] Sent summary to {to_number}")
    return True
