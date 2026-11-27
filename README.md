# Weeknote · 周报

[![test](https://github.com/wushiyi105-jpg/weeknote/workflows/test/badge.svg)](https://github.com/wushiyi105-jpg/weeknote/actions)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

![示例](assets/demo.gif)

周五下班前，把这一周散在任务、提交、日历里的事拼成一页。


## 功能特性

1. **多源合并**：task / git / calendar / manual 四个来源，标题归一化后同一条只留一份，状态取最靠后的那个。
2. **停滞标记**：未完成且 21 天没更新的，进风险段，扣 3 分。
3. **四段成文**：结果 / 进展 / 风险 / 下周；某段没内容写「本周无记录」。
4. **上周对比**：把上周没做完的事逐条对上这周状态，标题做模糊匹配（阈值 0.55），「企业微信通知模板」和「接入企业微信通知」能认成同一件。
5. **连续三周红线**：21 天没推进的单列一段，直接写「已 N 天没推进」，不埋在风险段里。
6. **岗位口径**：产品 / 运营 / 研发三套模板，写周报前先对一遍指标公式。
7. **字数上限**：超过 500 字在句号处截断，标「（已截断）」。
8. **数字守卫**：成文里的数字必须来自条目或本地统计。

### 规则与扣分

| rule_id | 含义 | 扣分 |
| --- | --- | --- |
| `rollup.duplicate` | 多源同事项，已合并 | 2 |
| `stale.three_weeks` | 21 天没推进 | 3 |
| `report.sections` | 四段里有空段 | 10 |
| `report.length` | 正文超 500 字被截断 | 5 |
| `guard.number` | 成文含清单外数字，整行丢弃 | 8 |

规则全部在 `weeknote/domain/rules/`，界面和命令行只调用，不写死。

## 快速开始

```bash
pip install -e ".[dev]"
python -m weeknote seed
python -m weeknote report --week 2026-W48
python -m weeknote report --week 2026-W48 --role product --out 周报.md
python -m weeknote compose --week 2026-W48
python -m weeknote serve        # http://127.0.0.1:8011
```

真实种子：20 条记录（覆盖 W46–W48 三周），合并成 10 项，其中「整理埋点口径」25 天未推进。
`report --week 2026-W48 --role product --out 周报.md` 输出 52 行：四段、上周对比表、连续三周红线、指标口径。

## 为什么不用通用大模型直接问

模型不知道哪条上周就写过了、哪件事已经三周没动。Weeknote 先在本地按标题归并、按最后更新时间筛停滞，
只把合并后的清单交给模型成文；成文里的每个数字都要能在清单里找到，找不到整行丢掉。

## 适用场景

- 每周五要交周报、但事情散在任务工具、代码提交和日历里的人。
- 想把「本周做了什么 / 卡在哪 / 下周干什么」一次写成能直接发出去的四段。
- 需要指出哪件事已经三周没动，而不是靠回忆。

### 边界

- 不接 Jira / GitHub API，来源由你写入或由别的脚本灌进来；
- 不做多人协作与审批流；
- 模型只负责改写措辞，扣分与合并全在本地。

## Roadmap

- 接 GitHub / GitLab API，提交记录自动进来，不用手抄。
- Linear / Jira 的 webhook 导入，省掉 task 源的手工录入。
- 周报模板切换：发给老板的版本和发给团队的版本分开。

## FAQ

**没有 API key 能用吗？**
能。离线模板把合并后的清单按四段拼出来，不调用模型，扣分照算。

**数据存在哪？**
本地 SQLite，默认 `data/weeknote.db`；`--db` 可以指到别处。

**端口能改吗？**
可以，`serve --port 9000`；默认 8011 与 Dockerfile 的 EXPOSE 一致。

**Docker 镜像验证了吗？**
CI 的 `docker` job 每次执行 `docker build .`，启动容器并轮询 `/health`；本机没有 Docker，本地未重复跑。

## 命令参考

| 命令 | 作用 | 常用参数 |
| --- | --- | --- |
| `seed` | 写入三周的真实记录。 | --db |
| `add` | 手动补一条。 | --title, --source, --detail, --status, --day, --db |
| `report` | 看四段结构与扣分。 | --week, --db |
| `compose` | 成文并落库（有 key 走模型，否则离线模板）。 | --week, --db |
| `jobs` | 周五提醒：入队与执行。 | --week, --run, --db |
| `doctor` | 四项体检，失败退出码 1。 | --db |
| `serve` | Web 界面。 | --port, --db |

全部命令都支持 `--help`；只读命令不带参数时读默认库 `data/weeknote.db`，写命令用 `--db` 指到别的库。

## 依赖说明

| 依赖 | 为什么装 | 不装会怎样 |
| --- | --- | --- |
| `fastapi` + `uvicorn[standard]` | Web 入口与 ASGI 服务 | 只有命令行，没有页面 |
| `jinja2` | 服务端渲染模板 | 页面出不来 |
| `pydantic` + `pydantic-settings` | 配置与数据结构校验，`.env` 直接生效 | 配置散在代码里，改端口要改源码 |
| `httpx` | 调模型与 webhook 的 HTTP 客户端 | 模型层与推送都不可用 |
| `typer` + `rich` | 命令行与终端表格 | 只能用 curl 调接口 |
| `sqlalchemy` + `alembic` | 本地库与迁移 | 表结构变更只能删库重来 |
| `pytest` / `pytest-cov` / `respx` / `freezegun`（dev） | 单测、覆盖率、HTTP 打桩、冻结时间 | 规则改动没有回归保护 |
| `ruff` / `mypy` / `pip-audit`（dev） | 风格、类型、依赖漏洞检查 | CI 只看测试，类型错误会漏进主干 |

装了 `uv` 的话，`uv sync --extra dev` 会按 `uv.lock` 装同一套版本。

## 工作原理

```mermaid
graph LR
  A[task] --> M[本地归并]
  B[git] --> M
  C[calendar] --> M
  D[manual] --> M
  M --> R[规则：重复 / 停滞 / 空段 / 字数]
  R --> P[模型成文 或 离线模板]
  P --> G[数字守卫]
  G --> O[四段周报 + SQLite]
```


domain 里是归并、停滞、四段、字数四条规则与守卫；app 负责把清单拼成报告。

## 目录结构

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

## 质量与供应链

- CI 的 Coverage 步骤带 `--fail-under=70`，覆盖率低于 70% 直接失败。
- `tests/test_app_fake.py` 用真实 `InMemoryStore` 跑主用例，并显式标注 `StorePort` 交给 mypy 做结构校验；测试不创建 SQLite 文件。
- Audit 步骤从 `uv.lock` 导出运行时依赖，再用 `pip-audit -r` 审计；开发工具链不进发布物，运行时依赖有漏洞就让 job 失败，不用 `|| true` 吞错。

## 容器验证

镜像由 CI 的 docker job 构建并探活验证；本机未装 Docker。

## 作者

罗之之 · GitHub [@wushiyi105-jpg](https://github.com/wushiyi105-jpg) · 15071889700