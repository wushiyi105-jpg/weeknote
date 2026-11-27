from __future__ import annotations

from datetime import date

from weeknote.app.jobs import enqueue_friday, run_due
from weeknote.doctor import run_doctor


class NullNotifier:
    def send(self, text: str) -> bool:
        return False


def test_job_enqueue_is_idempotent(store):
    assert enqueue_friday(store, "2026-W48", date(2026, 11, 27)) is True
    assert enqueue_friday(store, "2026-W48", date(2026, 11, 27)) is False


def test_run_due_without_report_stays_pending(store, settings):
    enqueue_friday(store, "2026-W48", date(2026, 11, 27))
    assert run_due(store, settings, date(2026, 11, 27), NullNotifier()) == 0
    pending = store.due_jobs(date(2026, 11, 28))
    assert len(pending) == 1
    assert pending[0].attempts == 1


def test_doctor_all_green(store, settings):
    checks, ok = run_doctor(settings)
    assert ok is True
    assert all(c.ok or not c.fatal for c in checks)
