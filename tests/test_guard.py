from __future__ import annotations

from datetime import date

from weeknote.domain.guard import allowed_numbers, check
from weeknote.domain.models import Item


def _allowed():
    items = [Item("上线门户", ["task"], "done", date(2026, 11, 25), ["改动 412 行"])]
    return allowed_numbers(items, {"done": ["上线门户"], "doing": ["x"], "risks": ["y"], "next": ["z"]})


def test_number_outside_ledger_dropped():
    text, findings = check("上线门户，改动 412 行\n本月增长 35%", _allowed())
    assert "412" in text
    assert "35%" not in text
    assert findings[0].rule_id == "guard.number"


def test_clean_text_untouched():
    text, findings = check("上线门户，改动 412 行", _allowed())
    assert findings == []
    assert text.startswith("上线门户")


def test_all_bad_lines_dropped_leaves_empty():
    text, findings = check("增长 99%\n留存 77%", _allowed())
    assert text == ""
    assert len(findings) == 2
