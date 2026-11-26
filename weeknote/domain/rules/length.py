"""字数：超过 500 字截断，并留一句说明。"""

from __future__ import annotations

LIMIT = 500
PENALTY = 5
MARK = "（已截断）"


def trim(body: str, limit: int = LIMIT) -> tuple[str, bool]:
    if len(body) <= limit:
        return body, False
    cut = body[:limit]
    idx = cut.rfind("。")
    if idx >= limit // 2:
        cut = cut[: idx + 1]
    return cut + MARK, True
