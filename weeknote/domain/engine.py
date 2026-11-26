"""把条目算成一份周报：合并 → 停滞 → 四段 → 截断。"""

from __future__ import annotations

from datetime import date

from .models import Entry, Report
from .rules.length import trim
from .rules.rollup import merge
from .rules.sections import split
from .rules.stale import stale


def build(entries: list[Entry], week: str, today: date | None = None) -> Report:
    today = today or date.today()
    items, findings = merge(entries)
    stale_findings = stale(items, today)
    findings.extend(stale_findings)
    risks = [f.target for f in stale_findings]
    groups, section_findings = split(items, risks)
    findings.extend(section_findings)
    return Report(
        week=week,
        done=groups["done"],
        doing=groups["doing"],
        risks=groups["risks"],
        next=groups["next"],
        findings=findings,
    )


def apply_length(report: Report) -> Report:
    body, cut = trim(report.body)
    report.body = body
    report.truncated = cut
    if cut:
        from .models import Finding

        report.findings.append(
            Finding("report.length", f"正文超过 500 字，已截断到 {len(body)} 字", 5, report.week)
        )
    return report
