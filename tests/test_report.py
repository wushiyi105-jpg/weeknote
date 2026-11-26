from __future__ import annotations

from datetime import date

from weeknote.app.run import build_for, compose, parse_week
from weeknote.domain.models import Report


def test_parse_week_returns_monday_to_sunday():
    start, end = parse_week("2026-W48")
    assert start == date(2026, 11, 23)
    assert end == date(2026, 11, 29)


def test_bad_week_is_rejected():
    import pytest

    with pytest.raises(ValueError):
        parse_week("2026-48")
    with pytest.raises(ValueError):
        parse_week("2026-W99")


def test_build_report_uses_entries_in_window(store):
    store.add_entry("task", "上线客户门户 v2", "灰度 20%", "done", date(2026, 11, 24))
    store.add_entry("git", "上线客户门户v2", "合并 3 个 PR", "done", date(2026, 11, 25))
    store.add_entry("task", "整理埋点口径", "", "todo", date(2026, 11, 2))
    report, items = build_for(store, "2026-W48", today=date(2026, 11, 27))
    assert report.week == "2026-W48"
    assert report.done[0].startswith("上线客户门户")
    assert any(f.rule_id == "rollup.duplicate" for f in report.findings)
    assert any(f.rule_id == "stale.three_weeks" for f in report.findings)
    assert len(items) == 2


def test_compose_offline_writes_report(store, settings):
    store.add_entry("task", "写 12 月路线图", "", "todo", date(2026, 11, 24))
    report, text = compose(store, settings, "2026-W48")
    assert "## 结果" in text
    assert store.get_report("2026-W48") is not None
    assert isinstance(report, Report)
