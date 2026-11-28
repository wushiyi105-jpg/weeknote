"""FastAPI + Jinja2：页面看周报，表单补记录。"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from ..adapters.llm import build_llm
from ..adapters.store import SqliteStore
from ..app.run import PROMPT, build_for, compose
from ..config import Settings

TEMPLATES = Jinja2Templates(directory=str(Path(__file__).resolve().parents[2] / "templates"))


def current_week() -> str:
    return date.today().strftime("%G-W%V")


def create_app(settings: Settings, store: SqliteStore | None = None) -> FastAPI:
    app = FastAPI(title="Weeknote", version="1.0.0")
    app.mount(
        "/static",
        StaticFiles(directory=str(Path(__file__).resolve().parents[2] / "static")),
        name="static",
    )
    store = store or SqliteStore(settings.db_path)
    llm = build_llm(settings.llm_base_url, settings.llm_api_key, settings.llm_model, PROMPT) if settings.llm_enabled else None

    def render(request: Request, week: str, error: str = "") -> HTMLResponse:
        report, items = build_for(store, week)
        return TEMPLATES.TemplateResponse(
            request,
            "index.html",
            {"week": week, "report": report, "items": items, "error": error,
             "today": date.today().isoformat(), "saved": store.get_report(week)},
        )

    @app.get("/", response_class=HTMLResponse)
    def index(request: Request, week: str = "") -> HTMLResponse:
        return render(request, week or current_week())

    @app.post("/add")
    def add(
        title: str = Form(...),
        source: str = Form("manual"),
        detail: str = Form(""),
        status: str = Form("doing"),
        day: str = Form(""),
    ) -> RedirectResponse:
        try:
            d = date.fromisoformat(day) if day else date.today()
            if not title.strip():
                raise ValueError("事项不能为空")
            store.add_entry(source, title.strip(), detail, status, d)
        except ValueError:
            return RedirectResponse(url=f"/?week={current_week()}&error=1", status_code=303)
        return RedirectResponse(url=f"/?week={d.strftime('%G-W%V')}", status_code=303)

    @app.post("/compose")
    def do_compose(week: str = Form(...)) -> RedirectResponse:
        try:
            compose(store, settings, week, llm)
        except ValueError:
            return RedirectResponse(url=f"/?week={current_week()}&error=week", status_code=303)
        return RedirectResponse(url=f"/?week={week}", status_code=303)

    @app.get("/export.md", response_class=PlainTextResponse)
    def export_md(week: str = "") -> PlainTextResponse:
        w = week or current_week()
        saved = store.get_report(w)
        body = saved[0] if saved else build_for(store, w)[0].body
        return PlainTextResponse(body, media_type="text/markdown; charset=utf-8")

    @app.get("/health")
    def health() -> dict[str, object]:
        return {"status": "ok", "week": current_week()}

    return app


def app_factory(settings: Settings | None = None) -> FastAPI:
    if settings is None:
        from ..config import settings as default_settings

        settings = default_settings
    return create_app(settings)

