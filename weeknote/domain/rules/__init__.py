"""规则表：每条 rule_id 对应一个扣分，测试里逐条断言。"""

RULES = {
    "rollup.duplicate": 2,
    "stale.three_weeks": 3,
    "report.sections": 10,
    "report.length": 5,
    "guard.number": 8,
}
