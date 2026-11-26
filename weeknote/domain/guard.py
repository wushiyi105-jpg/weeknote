"""数字守卫：成文里的数字必须来自条目或本地统计。"""

from __future__ import annotations

import re

from .models import Finding

NUM = re.compile(r"[0-9]+(?:\.[0-9]+)?%?")
PENALTY = 8


def allowed_numbers(items: list, groups: dict[str, list[str]]) -> set[str]:
    out: set[str] = set()
    for it in items:
        for text in [it.title, *it.details]:
            out.update(NUM.findall(text))
    for rows in groups.values():
        out.add(str(len(rows)))
    return out


def check(text: str, allowed: set[str]) -> tuple[str, list[Finding]]:
    kept: list[str] = []
    findings: list[Finding] = []
    for line in text.splitlines():
        bad = [n for n in NUM.findall(line) if n not in allowed]
        if bad:
            findings.append(
                Finding("guard.number", f"丢弃一行，含台账外数字 {sorted(bad)}", PENALTY, line[:40])
            )
            continue
        kept.append(line)
    return "\n".join(kept).strip(), findings
