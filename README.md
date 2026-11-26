# Weeknote · 周报

[![test](https://github.com/wushiyi105-jpg/weeknote/workflows/test/badge.svg)](https://github.com/wushiyi105-jpg/weeknote/actions)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

![示例](assets/demo.gif)

周五下班前，把这一周散在任务、提交、日历里的事拼成一页。

## 为什么不是再问一次模型

模型不知道哪条上周就写过了、哪件事已经三周没动。Weeknote 先在本地按标题归并、按最后更新时间筛停滞，
只把合并后的清单交给模型成文；成文里的每个数字都要能在清单里找到，找不到整行丢掉。

## 它做什么

1. **多源合并**：task / git / calendar / manual 四个来源，标题归一化后同一条只留一份，状态取最靠后的那个。
2. **停滞标记**：未完成且 21 天没更新的，进风险段，扣 3 分。
3. **四段成文**：结果 / 进展 / 风险 / 下周；某段没内容写「本周无记录」。
4. **字数上限**：超过 500 字在句号处截断，标「（已截断）」。
5. **数字守卫**：成文里的数字必须来自条目或本地统计。

## 怎么用

```bash
pip install -e ".[dev]"
python -m weeknote seed
python -m weeknote report --week 2026-W48
python -m weeknote compose --week 2026-W48
python -m weeknote serve        # http://127.0.0.1:8011
```

真实种子：8 条记录，合并成 7 项（「上线客户门户 v2」在 task 与 git 各有一条），其中「整理埋点口径」25 天未推进。
`report --week 2026-W48` 输出四段并列出扣分：`rollup.duplicate -2`、`stale.three_weeks -3`。

## 规则与扣分

| rule_id | 含义 | 扣分 |
| --- | --- | --- |
| `rollup.duplicate` | 多源同事项，已合并 | 2 |
| `stale.three_weeks` | 21 天没推进 | 3 |
| `report.sections` | 四段里有空段 | 10 |
| `report.length` | 正文超 500 字被截断 | 5 |
| `guard.number` | 成文含清单外数字，整行丢弃 | 8 |

规则全部在 `weeknote/domain/rules/`，界面和命令行只调用，不写死。

## 边界

- 不接 Jira / GitHub API，来源由你写入或由别的脚本灌进来；
- 不做多人协作与审批流；
- 模型只负责改写措辞，扣分与合并全在本地。

## 作者

shiyi · GitHub [@wushiyi105-jpg](https://github.com/wushiyi105-jpg) · wushiyi105@gmail.com
