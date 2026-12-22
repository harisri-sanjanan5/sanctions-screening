"""API request and response models. Field names are camelCase on the wire (payments-hub contract)."""

from pydantic import BaseModel, Field, validator


class ScreenRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    country: str | None = Field(None, description="ISO 3166-1 alpha-2 country of the party")
    entity_type: str | None = Field(None, alias="entityType", description="individual | entity | vessel")

    class Config:
        populate_by_name = True

    @validator("name")
    def strip_name(cls, value):  # noqa: N805
        stripped = value.strip()
        if not stripped:
            raise ValueError("name must not be blank")
        return stripped

    @validator("country")
    def upper_country(cls, value):  # noqa: N805
        return value.strip().upper() if value else value


class CandidateView(BaseModel):
    uid: str
    name: str
    matched_name: str = Field(..., alias="matchedName")
    program: str
    score: float

    class Config:
        populate_by_name = True


class ScreenResponse(BaseModel):
    potential_match: bool = Field(..., alias="potentialMatch")
    matched_entry: str | None = Field(None, alias="matchedEntry")
    score: float
    list_version: str = Field(..., alias="listVersion")
    request_id: str = Field(..., alias="requestId")
    candidates: list[CandidateView] = []

    class Config:
        populate_by_name = True


class BatchRequest(BaseModel):
    items: list[ScreenRequest] = Field(..., min_length=1, max_length=1000)


class BatchResponse(BaseModel):
    results: list[ScreenResponse]
    list_version: str = Field(..., alias="listVersion")

    class Config:
        populate_by_name = True


class ListInfo(BaseModel):
    version: str
    entries: int
    loaded_at: str = Field(..., alias="loadedAt")
    source: str

    class Config:
        populate_by_name = True
