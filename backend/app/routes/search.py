"""Semantic search and threshold endpoints."""

from fastapi import APIRouter, Request

from backend.app.deps import validate_text
from backend.app.schemas import SearchRequest, SearchResponse
from backend.db.repo import get_thresholds

router = APIRouter(prefix="/api", tags=["search"])


@router.post("/search", response_model=SearchResponse)
def search(body: SearchRequest, request: Request):
    state = request.app.state.ctx
    clean_text = validate_text(body.text)
    with state.lock:
        return state.matcher.search(
            clean_text,
            top_k=body.top_k,
            query_lang=body.query_lang,
            threshold_override=body.threshold,
        )


@router.get("/thresholds")
def thresholds(request: Request):
    state = request.app.state.ctx
    rows = get_thresholds(state.db)
    return {
        "thresholds": rows,
        "global_threshold": round(state.thresholds.global_threshold, 4),
    }
