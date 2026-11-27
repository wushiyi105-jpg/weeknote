"""周报成文：四段 + 上周对比 + 三周未推进 + 指标口径。"""

from __future__ import annotations

from datetime import date, timedelta
from difflib import SequenceMatcher

from ..domain.catalog import metrics_for, template_for
from ..domain.models import Entry, Report
from ..domain.rules.rollup import merge, normalize
from ..ports import StorePort
from .run import parse_week


def previous_week(week: str) -> str:
    start, _ = parse_week(week)
    return (start - timedelta(days=1)).strftime("%G-W%V")


def compare_last_week(store: StorePort, week: str, today: date) -> list[tuple[str, str, str]]:
    """上周未完成的事，这周到底动了没有。"""
    prev = previous_week(week)
    prev_start, prev_end = parse_week(prev)
    start, end = parse_week(week)
    prev_items, _ = merge(store.list_entries(prev_start, prev_end))
    current_items, _ = merge(store.list_entries(start, end))
    current = {normalize(i.title): i.status for i in current_items}

    def status_of(title: str) -> str | None:
        key = normalize(title)
        if key in current:
            return current[key]
        best: tuple[float, str | None] = (0.0, None)
        for item in current_items:
            ratio = SequenceMatcher(None, key, normalize(item.title)).ratio()
            if ratio > best[0]:
                best = (ratio, item.status)
        return best[1] if best[0] >= 0.55 else None

    rows: list[tuple[str, str, str]] = []
    for item in prev_items:
        if item.status == "done":
            continue
        now = status_of(item.title)
        label = {"done": "✅ 完成", "doing": "🟡 还在做", "todo": "🔴 没动"}.get(now or "", "🔴 没动")
        rows.append((item.title, item.status, label))
    return rows


def build_weekly(
    store: StorePort,
    report: Report,
    week: str,
    today: date,
    role: str = "product",
) -> str:
    tpl = template_for(role)
    start, end = parse_week(week)
    comparison = compare_last_week(store, week, today)
    stale = [f for f in report.findings if f.rule_id == "stale.three_weeks"]

    lines = [
        f"# 周报 {week} · {tpl['name']}",
        "",
        f"> {start.isoformat()} 至 {end.isoformat()}；{tpl['tone']}。"
        f"本周 {report.items_total} 项、扣分 {report.penalty_total}。",
        "",
    ]
    for key, label in (("done", "一、本周结果"), ("doing", "二、进展"), ("risks", "三、风险"), ("next", "四、下周")):
        lines += [f"## {label}", ""]
        lines += [f"- {x}" for x in getattr(report, key)] or ["- 本周无记录"]
        lines.append("")

    lines += ["## 五、上周说的事，做了没", ""]
    if comparison:
        lines += ["| 上周未完成 | 上周状态 | 这周 |", "| --- | --- | --- |"]
        for title, old, now in comparison:
            lines.append(f"| {title} | {old} | {now} |")
    else:
        lines.append("- 上周没有未完成记录，或没有上周数据。")
    lines.append("")

    lines += ["## 六、连续三周没推进（红）", ""]
    if stale:
        for f in stale:
            lines.append(f"- 🔴 **{f.message}**（{f.target}）")
    else:
        lines.append("- 没有连续三周没推进的事项。")
    lines.append("")

    lines += ["## 七、指标口径（写周报前先对一遍）", "", "| 指标 | 公式 | 备注 |", "| --- | --- | --- |"]
    for m in metrics_for(tpl):
        lines.append(f"| {m['name']} | {m['formula']} | {m['note']} |")
    lines += ["", f"**下周只做一件：** {report.next[0] if report.next else '本周没有明确计划'}", ""]
    lines += [
        "---",
        "",
        "说明：四段与三周未推进由本地规则算；模型只改写文字，不改事实。",
        "",
    ]
    return "\n".join(lines)


def all_entries(week: str, store: StorePort) -> list[Entry]:
    start, end = parse_week(week)
    return store.list_entries(start, end)
