"""用例层：取数 → 领域计算 → 模型成文 → 守卫 → 落库。"""

from __future__ import annotations

import re
from datetime import date, timedelta

from ..adapters.llm import build_llm
from ..adapters.store import SqliteStore
from ..config import Settings
from ..domain.engine import apply_length, build
from ..domain.guard import allowed_numbers, check
from ..domain.models import Report
from ..domain.render import render
from ..domain.rules.rollup import merge

WEEK_RE = re.compile(r"^\d{4}-W\d{2}$")


def parse_week(week: str) -> tuple[date, date]:
    if not WEEK_RE.match(week):
        raise ValueError("week 形如 2026-W48")
    year, _, num = week.partition("-W")
    try:
        start = date.fromisocalendar(int(year), int(num), 1)
    except ValueError as exc:
        raise ValueError(f"周号不合法：{week}") from exc
    return start, date.fromisocalendar(int(year), int(num), 7)


def facts_text(items: list, report: Report) -> str:
    lines = [f"week={report.week}", f"items={report.items_total}"]
    for it in items:
        lines.append(f"- [{it.status}] {it.title}｜来源 {','.join(it.sources)}｜{it.last_update}")
        for d in it.details:
            lines.append(f"  说明：{d}")
    for f in report.findings:
        lines.append(f"  扣分：{f.rule_id} {f.message}")
    return "\n".join(lines)


PROMPT = """你是周报写手。只能使用输入里出现的事实与数字。
输出四段 Markdown：## 结果 / ## 进展 / ## 风险 / ## 下周，每段 1-4 条短句。
不要编造项目名、日期、百分比；不要写"本周"以外的评价。"""


def build_for(store: SqliteStore, week: str, today: date | None = None) -> tuple[Report, list]:
    start, end = parse_week(week)
    today = today or date.today()
    history = store.list_until(end)
    stale_cutoff = end - timedelta(days=21)
    entries = [
        e
        for e in history
        if start <= e.updated_on <= end
        or (e.status != "done" and e.updated_on <= stale_cutoff)
    ]
    report = build(entries, week, today)
    report.body = render(week, {
        "done": report.done, "doing": report.doing,
        "risks": report.risks, "next": report.next,
    })
    apply_length(report)
    items, _ = merge(entries)
    return report, items


def compose(store: SqliteStore, settings: Settings, week: str) -> tuple[Report, str]:
    report, items = build_for(store, week)
    allowed = allowed_numbers(items, {
        "done": report.done, "doing": report.doing, "risks": report.risks, "next": report.next,
    })
    text = report.body
    if settings.llm_enabled:
        llm = build_llm(settings.llm_base_url, settings.llm_api_key, settings.llm_model, PROMPT)
        try:
            raw = llm.write(PROMPT, facts_text(items, report))
        except Exception:  # noqa: BLE001 模型挂了不挡住出报
            raw = ""
        if raw:
            guarded, guard_findings = check(raw, allowed)
            if guarded.strip():
                report.findings.extend(guard_findings)
                text = guarded
                report.body = guarded
                apply_length(report)
                text = report.body
    store.save_report(week, text, report.penalty_total)
    return report, text


