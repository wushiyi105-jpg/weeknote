# Weeknote · weekly report

[![test](https://github.com/wushiyi105-jpg/weeknote/workflows/test/badge.svg)](https://github.com/wushiyi105-jpg/weeknote/actions)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

![usage](assets/demo.gif)

Turn a week of tasks, commits and meetings into one page before Friday ends.

## Features

- Merges the same item coming from task / git / calendar / manual sources; the later status wins.
- Flags anything unfinished and untouched for 21 days as a risk (`stale.three_weeks`).
- Writes four sections (done / in progress / risks / next) and caps the body at 500 characters.
- Every number in the draft must exist in the merged list, otherwise the line is dropped.

Rules live in `weeknote/domain/rules/`; the CLI and the web layer only call them. The Chinese README lists every `rule_id` with its penalty.

## Quickstart

```bash
pip install -e ".[dev]"
python -m weeknote seed
python -m weeknote report --week 2026-W48
python -m weeknote compose --week 2026-W48
python -m weeknote serve        # http://127.0.0.1:8011
```

Run `python -m weeknote --help` for the full command list; `docker build -t weeknote . && docker run -p 8011:8011 weeknote` works the same way.

## Why not just ask a general LLM

The model does not know which line was already reported last week, nor which item has sat for three weeks. Weeknote merges, staleness-checks and counts locally, and only asks the model to phrase the result.

## When to use it

- You owe a weekly report on Friday and your work is scattered across tools.
- You want to name the item that has not moved for three weeks without relying on memory.

## Roadmap

- Pull commits from GitHub / GitLab automatically.
- Import tasks through Linear / Jira webhooks.

## FAQ

**Does it work without an API key?**
Yes. The offline template assembles the four sections; scoring stays the same.

**Where is the data?**
Local SQLite at `data/weeknote.db`, override with `--db`.

**Was the Docker image verified?**
Docker is not installed on the build machine, so `docker build .` was not run and the image is unverified; only the Dockerfile and ports were checked statically.

## Commands

See the Chinese README (`README.md`) for the command table with flags; every command supports `--help`.

## Dependencies

FastAPI + Uvicorn, Jinja2, pydantic / pydantic-settings, httpx, Typer + Rich, SQLAlchemy + Alembic; dev extras add pytest, pytest-cov, respx, freezegun, ruff, mypy, pip-audit. Version pinning lives in `uv.lock`.

## How it works

```mermaid
graph LR
  A[task] --> M[local merge]
  B[git] --> M
  C[calendar] --> M
  D[manual] --> M
  M --> R[rules: duplicate / stale / empty / length]
  R --> P[model write-up or offline template]
  P --> G[number guard]
  G --> O[four-part weekly report + SQLite]
```

## Layout

```
weeknote/
├── .github/
│   ├── ISSUE_TEMPLATE
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── workflows
├── assets/
│   └── demo.gif
├── data/
│   ├── seed.json
│   └── weeknote.db
├── migrations/
│   ├── __init__.py
│   ├── env.py
│   ├── script.py.mako
│   └── versions
├── prompts/
│   └── weeknote.md
├── templates/
│   └── index.html
├── tests/
│   └── … 11 项
├── weeknote/
│   └── … 9 项
├── CHANGELOG.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── Dockerfile
├── LICENSE
├── README.en.md
├── README.md
├── SECURITY.md
├── alembic.ini
├── pyproject.toml
```

## Author

Luo Zhizhi · GitHub [@wushiyi105-jpg](https://github.com/wushiyi105-jpg) · 15071889700
