"""真实内存 Store 跑 build_for：不建 SQLite，mypy 校验 StorePort。"""

from __future__ import annotations

from datetime import date
from typing import Any

from weeknote.app.run import build_for
from weeknote.domain.models import Entry
from weeknote.ports import StorePort


class InMemoryStore:
    def list_until(self, end: date) -> list[Entry]:
        return []

    def list_entries(self, start: date, end: date) -> list[Entry]:
        return []

    def save_report(self, week: str, body: str, penalty_total: int) -> None:
        return None

    def get_report(self, week: str) -> tuple[str, int] | None:
        return None

    def enqueue(self, idem_key: str, kind: str, payload: str, due_on: date) -> bool:
        return True

    def due_jobs(self, today: date) -> list[Any]:
        return []

    def finish_job(self, job_id: int, ok: bool, error: str = "") -> None:
        return None


def test_build_for_with_memory_store() -> None:
    store: StorePort = InMemoryStore()
    report, items = build_for(store, "2026-W01", date(2026, 1, 5))
    assert report.week == "2026-W01"
    assert items == []
