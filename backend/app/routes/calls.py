"""Model API call log and summary endpoints."""

from fastapi import APIRouter, Request

from backend.db.repo import get_api_calls, get_calls_summary

router = APIRouter(prefix="/api/calls", tags=["calls"])


@router.get("")
def list_calls(request: Request, limit: int = 200):
    state = request.app.state.ctx
    return {"calls": get_api_calls(state.db, limit=min(max(limit, 1), 1000))}


@router.get("/summary")
def calls_summary(request: Request):
    state = request.app.state.ctx
    return get_calls_summary(state.db)
