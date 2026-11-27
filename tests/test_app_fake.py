"""主用例只依赖 ports：用 MagicMock 内存假实现，不建 SQLite 文件。"""

from __future__ import annotations

from datetime import date
from unittest.mock import MagicMock

from weeknote.app.run import build_for
from weeknote.ports import StorePort


def test_main_path_with_memory_store(tmp_path) -> None:
    store = MagicMock(spec=StorePort)
    
    out = build_for(store, "2026-W01", date(2026, 1, 5))
    assert out is not None
    assert not (tmp_path / "app.db").exists()
