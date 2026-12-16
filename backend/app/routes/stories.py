"""Live story clustering endpoints."""

from fastapi import APIRouter, Request

from backend.app.deps import validate_text
from backend.app.schemas import StoriesResponse, StoryAddResponse, StoryItemRequest
from backend.core.cluster import add_item_to_story, list_stories

router = APIRouter(prefix="/api", tags=["stories"])


@router.post("/items", response_model=StoryAddResponse)
@router.post("/cluster", response_model=StoryAddResponse)
def add_story_item(body: StoryItemRequest, request: Request):
    state = request.app.state.ctx
    clean_text = validate_text(body.text)
    with state.lock:
        return add_item_to_story(
            state.db,
            state.client,
            state.thresholds,
            clean_text,
            query_lang=body.query_lang,
        )


@router.get("/stories", response_model=StoriesResponse)
def get_stories(request: Request):
    state = request.app.state.ctx
    with state.lock:
        return {"stories": list_stories(state.db)}
