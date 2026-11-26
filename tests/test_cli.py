from __future__ import annotations

from typer.testing import CliRunner

from weeknote.iface.cli import app


def test_cli_doctor_exit_zero(tmp_path):
    res = CliRunner().invoke(app, ["doctor", "--db", str(tmp_path / "c.db")])
    assert res.exit_code == 0


def test_cli_bad_week_exits_non_zero(tmp_path):
    res = CliRunner().invoke(app, ["report", "--week", "2026-99", "--db", str(tmp_path / "c.db")])
    assert res.exit_code == 2


def test_cli_add_then_report(tmp_path):
    db = str(tmp_path / "c.db")
    runner = CliRunner()
    assert runner.invoke(app, ["add", "--title", "写路线图", "--day", "2026-11-24", "--db", db]).exit_code == 0
    res = runner.invoke(app, ["report", "--week", "2026-W48", "--db", db])
    assert res.exit_code == 0
    assert "下周" in res.output
