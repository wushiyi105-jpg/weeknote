"""四段结构：结果 / 进展 / 风险 / 下周，缺一段就扣分。"""

from __future__ import annotations

from ..models import Finding, Item

PENALTY = 10
EMPTY = "本周无记录"


def split(items: list[Item], risks: list[str]) -> tuple[dict[str, list[str]], list[Finding]]:
    groups: dict[str, list[str]] = {
        "done": [i.title for i in items if i.status == "done"],
        "doing": [i.title for i in items if i.status == "doing"],
        "risks": list(risks),
        "next": [i.title for i in items if i.status == "todo" and i.title not in risks],
    }
    findings: list[Finding] = []
    if not items:
        return {k: [EMPTY] for k in groups}, findings
    labels = {"done": "结果", "doing": "进展", "risks": "风险", "next": "下周"}
    for key, rows in groups.items():
        if not rows:
            groups[key] = [EMPTY]
            findings.append(
                Finding("report.sections", f"{labels[key]}段为空，已写占位", PENALTY, key)
            )
    return groups, findings
