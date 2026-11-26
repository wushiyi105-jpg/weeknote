"""周五提醒：同一周只排一次，失败留 pending 等重试。"""

from __future__ import annotations

from datetime import date

from ..adapters.notify import WebhookNotifier
from ..adapters.store import SqliteStore
from ..config import Settings


def enqueue_friday(store: SqliteStore, week: str, due: date) -> bool:
    return store.enqueue(f"weeknote:{week}", "weekly_digest", week, due)


def run_due(store: SqliteStore, settings: Settings, today: date) -> int:
    notifier = WebhookNotifier(settings.webhook_url)
    sent = 0
    for job in store.due_jobs(today):
        body = store.get_report(job.payload)
        if body is None:
            store.finish_job(job.id, False, "还没生成周报")
            continue
        ok = notifier.send(f"周报 {job.payload}\n\n{body[0]}")
        store.finish_job(job.id, ok, "" if ok else "推送失败，等下次重试")
        sent += int(ok)
    return sent
