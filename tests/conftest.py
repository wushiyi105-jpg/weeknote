from __future__ import annotations

from datetime import date

import pytest

from weeknote.adapters.store import SqliteStore
from weeknote.config import Settings
from weeknote.domain.models import Entry


@pytest.fixture()
def store(tmp_path) -> SqliteStore:
    return SqliteStore(tmp_path / "t.db")


@pytest.fixture()
def settings(tmp_path) -> Settings:
    return Settings(db_path=tmp_path / "t.db", llm_api_key="", port=8011)


def entry(title: str, status: str = "doing", day: str = "2026-11-24", source: str = "task",
          detail: str = "", key: str = "k") -> Entry:
    return Entry(1, source, key, title, detail, status, date.fromisoformat(day))
