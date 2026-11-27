"""本地周报知识：3 类岗位模板与 12 条指标口径。"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

DATA = Path(__file__).resolve().parents[2] / "data"


def _load(name: str) -> dict[str, Any]:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def templates() -> list[dict[str, Any]]:
    return list(_load("role_templates.json")["templates"])


@lru_cache(maxsize=1)
def metrics() -> list[dict[str, Any]]:
    return list(_load("metric_defs.json")["metrics"])


def template_for(role: str) -> dict[str, Any]:
    for item in templates():
        if item["id"] == role or item["name"] == role:
            return item
    return templates()[0]


def metrics_for(template: dict[str, Any]) -> list[dict[str, Any]]:
    by_id = {m["id"]: m for m in metrics()}
    return [by_id[mid] for mid in template["metrics"] if mid in by_id]


def examples() -> list[Path]:
    return sorted((DATA / "examples").glob("*.md"))
