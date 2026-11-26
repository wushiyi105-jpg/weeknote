"""多源合并：同一事项在不同来源里出现，只留一条。"""

from __future__ import annotations

import re

from ..models import Entry, Finding, Item

STATUS_RANK = {"todo": 0, "doing": 1, "done": 2}
PENALTY = 2


def normalize(title: str) -> str:
    return re.sub(r"[\s\W_]+", "", title).lower()


def merge(entries: list[Entry]) -> tuple[list[Item], list[Finding]]:
    groups: dict[str, list[Entry]] = {}
    for e in entries:
        groups.setdefault(normalize(e.title) or e.key, []).append(e)

    items: list[Item] = []
    findings: list[Finding] = []
    for _key, rows in groups.items():
        best = max(rows, key=lambda r: (STATUS_RANK.get(r.status, 0), r.updated_on))
        details = sorted({r.detail for r in rows if r.detail})
        items.append(
            Item(
                title=best.title,
                sources=sorted({r.source for r in rows}),
                status=best.status,
                last_update=max(r.updated_on for r in rows),
                details=details,
            )
        )
        if len(rows) > 1:
            findings.append(
                Finding(
                    "rollup.duplicate",
                    f"{len(rows)} 条同事项已合并：{best.title}",
                    PENALTY,
                    best.title,
                )
            )
    items.sort(key=lambda i: (STATUS_RANK.get(i.status, 0), i.last_update), reverse=True)
    return items, findings
