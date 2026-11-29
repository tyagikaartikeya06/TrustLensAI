
from pydantic import BaseModel, Field


class URLAnalyzeRequest(BaseModel):

    url: str = Field(
        min_length=5,
        max_length=2048,
        description="URL submitted for risk analysis"
    )
