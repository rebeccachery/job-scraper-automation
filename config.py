
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Defaults for the scraper and filters, overridable via environment variables.

    Notifier credentials (SMTP_*, TWILIO_*) are intentionally read directly
    from os.environ by automation/email_notifier.py and
    automation/sms_notifier.py rather than through this class, so those
    modules stay usable standalone. Call `dotenv.load_dotenv()` before
    constructing `Settings` (main.py does this) so a local .env file is
    visible to both this class and the notifiers.
    """

    model_config = SettingsConfigDict(extra="ignore")

    companies: str = "stripe,airbnb,figma,coinbase,palantir"
    job_title: str = "Engineer"
    job_location: str | None = None
    max_jobs_per_source: int = 50

    notify_email: str | None = None
    notify_sms: str | None = None

    @property
    def companies_list(self) -> list[str]:
        return [c.strip() for c in self.companies.split(",") if c.strip()]
