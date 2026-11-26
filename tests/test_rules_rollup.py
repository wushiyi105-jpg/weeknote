from __future__ import annotations

from datetime import date

from tests.conftest import entry
from weeknote.domain.rules.rollup import merge, normalize


def test_normalize_ignores_space_and_case():
    assert normalize("上线 客户门户V2") == normalize("上线客户门户v2")


def test_same_item_merges_to_one_with_rule_id():
    items, findings = merge([entry("上线客户门户 v2", "done", "2026-11-24", "task"),
                             entry("上线客户门户v2", "done", "2026-11-25", "git")])
    assert len(items) == 1
    assert items[0].sources == ["git", "task"]
    assert findings[0].rule_id == "rollup.duplicate"


def test_different_items_stay_separate():
    items, findings = merge([entry("A 事项"), entry("B 事项", "done")])
    assert len(items) == 2
    assert findings == []


def test_status_prefers_done_and_latest_date():
    items, _ = merge([entry("同一件事", "doing", "2026-11-20"), entry("同一件事", "done", "2026-11-26")])
    assert items[0].status == "done"
    assert items[0].last_update == date(2026, 11, 26)
