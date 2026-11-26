from __future__ import annotations

from datetime import date

from tests.conftest import entry
from weeknote.domain.rules.rollup import merge
from weeknote.domain.rules.stale import stale


def _items(*entries):
    return merge(list(entries))[0]


def test_three_weeks_untouched_is_flagged():
    items = _items(entry("整理埋点口径", "todo", "2026-11-02"))
    findings = stale(items, date(2026, 11, 27))
    assert findings[0].rule_id == "stale.three_weeks"
    assert "25 天" in findings[0].message


def test_recent_update_not_flagged():
    items = _items(entry("接入企业微信", "doing", "2026-11-25"))
    assert stale(items, date(2026, 11, 27)) == []


def test_done_items_never_stale():
    items = _items(entry("上线门户", "done", "2026-11-01"))
    assert stale(items, date(2026, 11, 27)) == []
