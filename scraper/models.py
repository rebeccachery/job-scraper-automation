from pydantic import BaseModel, ConfigDict, Field


class Job(BaseModel):
    """A single normalized job posting, regardless of which board it came from.

    Field aliases match the original CSV column names so existing output
    files stay readable; `populate_by_name` lets callers construct instances
    with the plain Python field names instead.
    """

    model_config = ConfigDict(populate_by_name=True)

    title: str = Field(alias="Job Title")
    company: str = Field(alias="Company")
    location: str = Field(default="Not listed", alias="Location")
    posted_date: str = Field(default="Not listed", alias="Posted Date")
    experience: str = Field(default="Not listed", alias="Experience")
    description: str = Field(default="", alias="Job Description")
    source: str = Field(default="", alias="Source")
    url: str = Field(default="", alias="URL")
