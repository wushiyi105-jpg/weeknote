"""命令行入口：seed / add / report / compose / jobs / doctor / serve。"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from ..adapters.llm import build_llm
from ..adapters.notify import WebhookNotifier
from ..adapters.store import SqliteStore
from ..app.jobs import enqueue_friday, run_due
from ..app.run import PROMPT, build_for, compose
from ..app.weekly import build_weekly
from ..config import Settings
from ..config import settings as default_settings
from ..doctor import main as doctor_main

app = typer.Typer(help="周报：一周的事拼成一页", no_args_is_help=True)
console = Console()


def _settings(db: Path | None, port: int | None = None) -> Settings:
    s = default_settings.model_copy(deep=True)
    if db:
        s.db_path = db
    if port:
        s.port = port
    return s


def _store(settings: Settings) -> SqliteStore:
    return SqliteStore(settings.db_path)


@app.command()
def seed(db: Path = typer.Option(None, help="数据库路径")) -> None:
    """写入三周的真实记录。"""
    s = _settings(db)
    store = _store(s)
    data = json.loads(
        (Path(__file__).resolve().parents[2] / "data" / "seed.json").read_text(encoding="utf-8")
    )
    for row in data["entries"]:
        store.add_entry(
            row["source"], row["title"], row.get("detail", ""), row["status"],
            date.fromisoformat(row["updated_on"]), row.get("key", ""),
        )
    console.print(f"已写入 {len(data['entries'])} 条记录")


@app.command()
def add(
    title: str = typer.Option(..., help="事项"),
    source: str = typer.Option("manual"),
    detail: str = typer.Option(""),
    status: str = typer.Option("doing"),
    day: str = typer.Option("", help="YYYY-MM-DD，默认今天"),
    db: Path = typer.Option(None),
) -> None:
    """手动补一条。"""
    s = _settings(db)
    store = _store(s)
    try:
        d = date.fromisoformat(day) if day else date.today()
        store.add_entry(source, title, detail, status, d)
    except ValueError as exc:
        console.print(f"[red]{exc}[/]")
        raise typer.Exit(code=2) from exc
    console.print(f"已加：{title}（{status}）")


@app.command()
def report(
    week: str = typer.Option("", help="2026-W48，默认本周"),
    role: str = typer.Option("product", help="product / ops / dev"),
    out: Path = typer.Option(None, help="输出 Markdown；不填看终端表格"),
    db: Path = typer.Option(None),
) -> None:
    """看四段结构与扣分；--out 直接出可发周报。"""
    s = _settings(db)
    w = week or date.today().strftime("%G-W%V")
    try:
        report_obj, _ = build_for(_store(s), w)
    except ValueError as exc:
        console.print(f"[red]{exc}[/]")
        raise typer.Exit(code=2) from exc
    if out:
        body = build_weekly(_store(s), report_obj, w, date.today(), role)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(body, encoding="utf-8")
        console.print(f"[green]已写出[/] {out}（{len(body.splitlines())} 行）")
        return
    table = Table(title=f"周报 {w}")
    table.add_column("段")
    table.add_column("内容")
    for label, rows in [("结果", report_obj.done), ("进展", report_obj.doing),
                        ("风险", report_obj.risks), ("下周", report_obj.next)]:
        table.add_row(label, "\n".join(rows))
    console.print(table)
    if report_obj.findings:
        console.print("扣分明细：")
        for f in report_obj.findings:
            console.print(f"  [yellow]{f.rule_id}[/] -{f.penalty} {f.message}")
    console.print(f"合计扣分 {report_obj.penalty_total}")


@app.command("compose")
def compose_cmd(
    week: str = typer.Option("", "--week"),
    out: Path = typer.Option(None, help="写成 Markdown 文件"),
    db: Path = typer.Option(None),
) -> None:
    """成文并落库（有 key 走模型，否则离线模板）。"""
    s = _settings(db)
    w = week or date.today().strftime("%G-W%V")
    try:
        _, text = compose(
            _store(s),
            s,
            w,
            build_llm(s.llm_base_url, s.llm_api_key, s.llm_model, PROMPT) if s.llm_enabled else None,
        )
    except ValueError as exc:
        console.print(f"[red]{exc}[/]")
        raise typer.Exit(code=2) from exc
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        console.print(f"[green]已写出[/] {out}（{len(text.splitlines())} 行）")
        return
    console.print(text)


@app.command()
def jobs(
    week: str = typer.Option("", help="排哪一周的提醒"),
    run: bool = typer.Option(False, "--run", help="立刻执行到期任务"),
    db: Path = typer.Option(None),
) -> None:
    """周五提醒：入队与执行。"""
    s = _settings(db)
    store = _store(s)
    w = week or date.today().strftime("%G-W%V")
    if run:
        n = run_due(store, s, date.today(), WebhookNotifier(s.webhook_url))
        console.print(f"发出 {n} 条")
        return
    ok = enqueue_friday(store, w, date.today())
    console.print("已入队" if ok else "这周已经排过")


@app.command()
def doctor(db: Path = typer.Option(None)) -> None:
    """四项体检，失败退出码 1。"""
    raise typer.Exit(code=doctor_main(_settings(db)))


@app.command()
def serve(port: int = typer.Option(None), db: Path = typer.Option(None)) -> None:
    """Web 界面。"""
    import uvicorn

    from .web import create_app

    s = _settings(db, port)
    uvicorn.run(create_app(s), host="127.0.0.1", port=s.port)


if __name__ == "__main__":
    app()
