from __future__ import annotations

from datetime import date

from fastapi.testclient import TestClient

from weeknote.iface.web import create_app


def test_index_renders(store, settings):
    client = TestClient(create_app(settings, store))
    resp = client.get("/")
    assert resp.status_code == 200
    assert "Weeknote" in resp.text


def test_add_and_compose_flow(store, settings):
    client = TestClient(create_app(settings, store))
    store.add_entry("task", "上线客户门户", "", "done", date(2026, 11, 24))
    client.post("/add", data={"title": "补一条", "source": "manual", "status": "todo",
                              "detail": "", "day": "2026-11-24"})
    resp = client.post("/compose", data={"week": "2026-W48"}, follow_redirects=False)
    assert resp.status_code == 303
    assert "## 结果" in client.get("/export.md?week=2026-W48").text


def test_bad_date_is_redirected_not_500(store, settings):
    client = TestClient(create_app(settings, store))
    resp = client.post("/add", data={"title": "x", "source": "manual", "status": "todo",
                                     "detail": "", "day": "2026-13-40"}, follow_redirects=False)
    assert resp.status_code == 303
