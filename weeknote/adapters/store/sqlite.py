"""SQLite 存储：entries / reports / jobs，jobs 带幂等键。"""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import Date, DateTime, Integer, String, Text, inspect, select
from sqlalchemy.orm import Mapped, Session, mapped_column, sessionmaker

from ...domain.models import Entry
from .base import Base, make_engine, make_session

STATUSES = ("todo", "doing", "done")


class EntryRow(Base):
    __tablename__ = "entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source: Mapped[str] = mapped_column(String(24))
    key: Mapped[str] = mapped_column(String(80), default="")
    title: Mapped[str] = mapped_column(String(200))
    detail: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(12), default="doing")
    updated_on: Mapped[date] = mapped_column(Date)


class ReportRow(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    week: Mapped[str] = mapped_column(String(12), unique=True)
    body: Mapped[str] = mapped_column(Text, default="")
    penalty: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class JobRow(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    idem_key: Mapped[str] = mapped_column(String(80), unique=True)
    kind: Mapped[str] = mapped_column(String(24))
    payload: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(12), default="pending")
    due_on: Mapped[date] = mapped_column(Date)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    error: Mapped[str] = mapped_column(Text, default="")


def _upgrade_schema(engine) -> None:
    root = next(p for p in Path(__file__).resolve().parents if (p / "alembic.ini").exists())
    cfg = Config(str(root / "alembic.ini"))
    cfg.set_main_option("script_location", str(root / "migrations"))
    cfg.set_main_option("sqlalchemy.url", f"sqlite:///{engine.url.database}")
    command.upgrade(cfg, "head")


class SqliteStore:
    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self.engine = make_engine(self.path)
        self.session: sessionmaker[Session] = make_session(self.engine)
        self.init_schema()

    def init_schema(self) -> None:
        _upgrade_schema(self.engine)

    def schema_ok(self) -> bool:
        names = set(inspect(self.engine).get_table_names())
        return {"entries", "reports", "jobs"} <= names

    def summary(self) -> str:
        with self.session() as s:
            n = len(s.scalars(select(EntryRow)).all())
            r = len(s.scalars(select(ReportRow)).all())
        return f"{n} 条记录、{r} 份周报"

    # entries
    def add_entry(
        self, source: str, title: str, detail: str, status: str, updated_on: date, key: str = ""
    ) -> int:
        if status not in STATUSES:
            raise ValueError(f"status 只能是 {STATUSES}")
        with self.session() as s:
            row = EntryRow(
                source=source, title=title, detail=detail, status=status,
                updated_on=updated_on, key=key,
            )
            s.add(row)
            s.commit()
            return int(row.id)

    def list_entries(self, start: date, end: date) -> list[Entry]:
        with self.session() as s:
            rows = s.scalars(
                select(EntryRow).where(EntryRow.updated_on >= start, EntryRow.updated_on <= end)
            ).all()
        return [
            Entry(r.id, r.source, r.key, r.title, r.detail, r.status, r.updated_on) for r in rows
        ]

    def all_entries(self) -> list[Entry]:
        with self.session() as s:
            rows = s.scalars(select(EntryRow)).all()
        return [
            Entry(r.id, r.source, r.key, r.title, r.detail, r.status, r.updated_on) for r in rows
        ]

    def list_until(self, end: date) -> list[Entry]:
        with self.session() as s:
            rows = s.scalars(select(EntryRow).where(EntryRow.updated_on <= end)).all()
        return [
            Entry(r.id, r.source, r.key, r.title, r.detail, r.status, r.updated_on) for r in rows
        ]

    # reports
    def save_report(self, week: str, body: str, penalty: int) -> None:
        with self.session() as s:
            row = s.scalar(select(ReportRow).where(ReportRow.week == week))
            if row is None:
                row = ReportRow(week=week, body=body, penalty=penalty)
                s.add(row)
            else:
                row.body = body
                row.penalty = penalty
                row.created_at = datetime.now()
            s.commit()

    def get_report(self, week: str) -> tuple[str, int] | None:
        with self.session() as s:
            row = s.scalar(select(ReportRow).where(ReportRow.week == week))
        return (row.body, row.penalty) if row else None

    # jobs
    def enqueue(self, idem_key: str, kind: str, payload: str, due_on: date) -> bool:
        with self.session() as s:
            if s.scalar(select(JobRow).where(JobRow.idem_key == idem_key)):
                return False
            s.add(JobRow(idem_key=idem_key, kind=kind, payload=payload, due_on=due_on))
            s.commit()
            return True

    def due_jobs(self, today: date) -> list[JobRow]:
        with self.session() as s:
            return list(
                s.scalars(
                    select(JobRow).where(JobRow.status == "pending", JobRow.due_on <= today)
                ).all()
            )

    def finish_job(self, job_id: int, ok: bool, error: str = "") -> None:
        with self.session() as s:
            row = s.get(JobRow, job_id)
            if row is None:
                return
            row.status = "done" if ok else "pending"
            row.attempts += 1
            row.error = error
            s.commit()

