from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .registry import SOURCE_REGISTRY
from .service import build_dashboard_payload, fetch_source, list_sources


BASE_DIR = Path(__file__).resolve().parent
TEMPLATES = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def create_app() -> FastAPI:
    app = FastAPI(
        title="PigCode Collector",
        description="Forum aggregation dashboard and API",
        version="0.2.0",
    )

    app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

    @app.get("/", response_class=HTMLResponse)
    def index(request: Request) -> HTMLResponse:
        return TEMPLATES.TemplateResponse(
            request=request,
            name="index.html",
            context={"sources": list_sources()},
        )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/api/sources")
    def api_sources() -> dict[str, object]:
        return {"sources": list_sources()}

    @app.get("/api/dashboard")
    def api_dashboard(
        source: str = Query(default="all"),
        refresh: bool = Query(default=False),
    ) -> dict[str, object]:
        if source != "all" and source not in SOURCE_REGISTRY:
            raise HTTPException(status_code=404, detail=f"Unknown source: {source}")
        return build_dashboard_payload(selected_source=source, force_refresh=refresh)

    @app.get("/api/results/{source_id}")
    def api_result(
        source_id: str,
        refresh: bool = Query(default=False),
    ) -> dict[str, object]:
        if source_id not in SOURCE_REGISTRY:
            raise HTTPException(status_code=404, detail=f"Unknown source: {source_id}")
        return {"result": fetch_source(source_id, force_refresh=refresh).to_dict()}

    return app
