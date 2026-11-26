from __future__ import annotations

from weeknote.domain.rules.length import LIMIT, trim


def test_short_body_untouched():
    body, cut = trim("一二三")
    assert cut is False and body == "一二三"


def test_long_body_truncated_with_mark():
    body = "句子。" * 200
    out, cut = trim(body)
    assert cut is True
    assert len(out) <= LIMIT + len("（已截断）")
    assert out.endswith("（已截断）")
