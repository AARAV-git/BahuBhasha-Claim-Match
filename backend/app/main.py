"""FastAPI application factory, error contract handlers, and static SPA serving."""

import pathlib
import threading

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.app.deps import AppState, BadInputError
from backend.app.routes import calls, demo, eval as eval_routes, health, search, stories
from backend.clients.param_client import ModelUnavailableError, ParamClient, RateLimitError
from backend.core.index import VectorIndex
from backend.core.matcher import ClaimMatcher
from backend.core.thresholds import ThresholdStore
from backend.db import repo


def create_app(db=None, client=None) -> FastAPI:
    app = FastAPI(title="BahuBhasha Claim Match", version="1.0.0")
    db_conn = db or repo.connect()
    param_client = client or ParamClient(db_conn)
    index = VectorIndex(db_conn)
    thresholds = ThresholdStore(db_conn)
    matcher = ClaimMatcher(index, thresholds, param_client)
    app.state.ctx = AppState(
        db=db_conn,
        client=param_client,
        index=index,
        thresholds=thresholds,
        matcher=matcher,
        lock=threading.Lock(),
    )

    @app.exception_handler(BadInputError)
    async def handle_bad_input(_req: Request, exc: BadInputError):
        return JSONResponse(
            status_code=400,
            content={"error": {"code": "bad_input", "message": str(exc)}},
        )

    @app.exception_handler(RateLimitError)
    async def handle_rate_limit(_req: Request, exc: RateLimitError):
        return JSONResponse(
            status_code=429,
            content={"error": {"code": "rate_limited", "message": str(exc)}},
        )

    @app.exception_handler(ModelUnavailableError)
    async def handle_model_unavailable(_req: Request, exc: ModelUnavailableError):
        return JSONResponse(
            status_code=503,
            content={"error": {"code": "model_unavailable", "message": str(exc)}},
        )

    app.include_router(health.router)
    app.include_router(search.router)
    app.include_router(stories.router)
    app.include_router(eval_routes.router)
    app.include_router(calls.router)
    app.include_router(demo.router)

    @app.get("/ping")
    def ping():
        return {"ok": True, "indexed": len(index.meta)}

    dist_dir = pathlib.Path("frontend/dist")
    if dist_dir.exists() and (dist_dir / "index.html").exists():
        assets_dir = dist_dir / "assets"
        if assets_dir.exists():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")
        demo_dir = dist_dir / "demo"
        if demo_dir.exists():
            app.mount("/demo", StaticFiles(directory=str(demo_dir)), name="demo")

        @app.get("/{full_path:path}")
        def serve_spa(full_path: str):
            candidate = dist_dir / full_path
            if full_path and candidate.is_file():
                return FileResponse(str(candidate))
            return FileResponse(str(dist_dir / "index.html"))
    else:

        @app.get("/")
        def fallback_home():
            return FileResponse("frontend/index.html")

    return app
