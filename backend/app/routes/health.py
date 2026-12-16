"""Health and language metadata endpoints."""

from fastapi import APIRouter, Request

from backend.core.script_detect import LANGUAGES, SCRIPT_NAMES

router = APIRouter(prefix="/api", tags=["meta"])


@router.get("/health")
def health(request: Request):
    state = request.app.state.ctx
    live_ok = state.client.is_live_configured()
    return {
        "ok": True,
        "db_loaded": True,
        "indexed_vectors": len(state.index.meta),
        "model_reachable": live_ok,
        "mode": "live" if live_ok else "demo",
    }


@router.get("/languages")
def languages():
    return {"languages": LANGUAGES, "scripts": SCRIPT_NAMES}
