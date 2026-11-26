"""离线成文：没有模型时也能出一页。"""

from __future__ import annotations

LABELS = [("done", "结果"), ("doing", "进展"), ("risks", "风险"), ("next", "下周")]


def render(week: str, groups: dict[str, list[str]]) -> str:
    lines = [f"# 周报 {week}", ""]
    for key, label in LABELS:
        lines.append(f"## {label}")
        for row in groups[key]:
            lines.append(f"- {row}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
