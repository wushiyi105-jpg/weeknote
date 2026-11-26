"""停滞：三周没推进的未完成事项，必须写进风险段。"""

from __future__ import annotations

from datetime import date

from ..models import Finding, Item

STALE_DAYS = 21
PENALTY = 3


def stale(items: list[Item], today: date) -> list[Finding]:
    out: list[Finding] = []
    for it in items:
        if it.status == "done":
            continue
        days = (today - it.last_update).days
        if days >= STALE_DAYS:
            out.append(
                Finding(
                    "stale.three_weeks",
                    f"{it.title} 已 {days} 天没推进",
                    PENALTY,
                    it.title,
                )
            )
    return out
