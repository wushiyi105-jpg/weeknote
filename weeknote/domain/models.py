"""领域对象：只描述事实，不碰数据库与网络。"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


@dataclass(frozen=True)
class Entry:
    id: int
    source: str
    key: str
    title: str
    detail: str
    status: str
    updated_on: date


@dataclass
class Item:
    title: str
    sources: list[str]
    status: str
    last_update: date
    details: list[str]


@dataclass
class Finding:
    rule_id: str
    message: str
    penalty: int
    target: str = ""


@dataclass
class Report:
    week: str
    done: list[str] = field(default_factory=list)
    doing: list[str] = field(default_factory=list)
    risks: list[str] = field(default_factory=list)
    next: list[str] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)
    body: str = ""
    truncated: bool = False

    @property
    def penalty_total(self) -> int:
        return sum(f.penalty for f in self.findings)

    @property
    def items_total(self) -> int:
        return len(set(self.done) | set(self.doing) | set(self.risks) | set(self.next))
