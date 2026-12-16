"""Pydantic request/response schemas and API error contract."""

from pydantic import BaseModel, Field


class ApiErrorDetail(BaseModel):
    code: str
    message: str


class ApiErrorResponse(BaseModel):
    error: ApiErrorDetail


class SearchRequest(BaseModel):
    text: str
    top_k: int = Field(default=10, ge=1, le=50)
    query_lang: str | None = None
    threshold: float | None = Field(default=None, ge=0.0, le=1.0)


class MatchItem(BaseModel):
    sentence_id: int
    lang_code: str
    lang_name: str
    native_name: str
    script: str
    domain: str
    text: str
    score: float
    threshold_used: float
    threshold_source: str
    passed: bool
    flags: list[str]


class SearchResponse(BaseModel):
    query: str
    detected_script: str
    query_lang: str
    guessed_lang: str
    model_calls_made: int
    matches: list[MatchItem]


class StoryItemRequest(BaseModel):
    text: str
    query_lang: str | None = None


class UserItemOut(BaseModel):
    id: int
    text: str
    lang: str
    script: str
    cluster_id: int
    ts: str


class StoryAddResponse(BaseModel):
    cluster_id: int
    is_new_story: bool
    similarity: float
    languages: list[str]
    items: list[UserItemOut]


class StoryGroup(BaseModel):
    cluster_id: int
    language_count: int
    languages: list[str]
    item_count: int
    items: list[UserItemOut]


class StoriesResponse(BaseModel):
    stories: list[StoryGroup]


class HealthResponse(BaseModel):
    ok: bool
    db_loaded: bool
    indexed_vectors: int
    model_reachable: bool
    mode: str
