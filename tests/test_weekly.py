"""新功能：岗位模板、上周对比、三周红线、一条命令成文。"""

from __future__ import annotations

from datetime import date

from typer.testing import CliRunner

from weeknote.app.weekly import compare_last_week, previous_week
from weeknote.domain.catalog import examples, metrics, templates
from weeknote.iface.cli import app

runner = CliRunner()


def test_catalog_has_three_roles_twelve_metrics_three_examples() -> None:
    assert len(templates()) == 3
    assert len(metrics()) == 12
    assert len(examples()) == 3


def test_previous_week_and_seed(tmp_path) -> None:
    db = str(tmp_path / "w.db")
    result = runner.invoke(app, ["seed", "--db", db])
    assert result.exit_code == 0
    assert "20 条" in result.output
    assert previous_week("2026-W48") == "2026-W47"


def test_report_writes_comparison_and_red(tmp_path) -> None:
    db = str(tmp_path / "w.db")
    runner.invoke(app, ["seed", "--db", db])
    out = tmp_path / "周报.md"
    result = runner.invoke(app, ["report", "--week", "2026-W48", "--role", "dev", "--out", str(out), "--db", db])
    assert result.exit_code == 0
    body = out.read_text(encoding="utf-8")
    assert "研发周报" in body
    assert "上周说的事，做了没" in body
    assert "连续三周没推进" in body
    assert "指标口径" in body
    assert "🔴" in body


def test_comparison_finds_unfinished_work(tmp_path) -> None:
    db = str(tmp_path / "c.db")
    from weeknote.adapters.store import SqliteStore

    store = SqliteStore(db)
    store.add_entry("task", "整理埋点口径", "", "todo", date(2026, 11, 16))
    rows = compare_last_week(store, "2026-W48", date(2026, 11, 27))
    assert any(title == "整理埋点口径" for title, _, _ in rows)
