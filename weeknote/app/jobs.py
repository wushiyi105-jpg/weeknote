"""周五提醒：同一周只排一次，失败留 pending 等重试。"""

from __future__ import annotations

from datetime import date

from ..config import Settings
from ..ports import NotifierPort, StorePort


def enqueue_friday(store: StorePort, week: str, due: date) -> bool:
    return store.enqueue(f"weeknote:{week}", "weekly_digest", week, due)


def run_due(store: StorePort, settings: Settings, today: date, notifier: NotifierPort) -> int:
    sent = 0
    for job in store.due_jobs(today):
        body = store.get_report(job.payload)
        if body is None:
            from .run import compose

            try:
                _, text = compose(store, settings, job.payload)
            except ValueError as exc:
                store.finish_job(job.id, False, f"生成周报失败：{exc}")
                continue
            body = (text, 0)
        ok = notifier.send(f"周报 {job.payload}\n\n{body[0]}")
        store.finish_job(job.id, ok, "" if ok else "推送失败，等下次重试")
        sent += int(ok)
    return sent
