from __future__ import annotations

from datetime import date

from weeknote.domain.models import Item
from weeknote.domain.rules.sections import split


def test_four_sections_from_items():
    items = [Item("已完成", ["task"], "done", date(2026, 11, 25), []),
             Item("在做", ["git"], "doing", date(2026, 11, 25), []),
             Item("待办", ["task"], "todo", date(2026, 11, 25), [])]
    groups, findings = split(items, ["已完成 20 天没动"])
    assert set(groups) == {"done", "doing", "risks", "next"}
    assert groups["risks"] == ["已完成 20 天没动"]
    assert findings == []


def test_missing_section_gets_placeholder_and_rule_id():
    items = [Item("在做", ["git"], "doing", date(2026, 11, 25), [])]
    groups, findings = split(items, [])
    assert groups["done"] == ["本周无记录"]
    assert any(f.rule_id == "report.sections" for f in findings)


def test_no_data_writes_placeholder_without_penalty():
    groups, findings = split([], [])
    assert groups["done"] == ["本周无记录"]
    assert findings == []
