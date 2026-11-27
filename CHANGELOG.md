# 更新记录

## Unreleased

- `0001_init` 改为显式 `op.create_table` / `op.create_index`，运行期走 `alembic upgrade`
- `app/` 只依赖 `ports`，新增内存假实现用例
- 开 ruff `E2`/`E3`；CI 增加 `docker build` 与 `/health` 探活

## 1.0.0

- 四个来源合并，标题归一化去重
- 停滞 21 天进风险段
- 四段结构与 500 字截断
- 数字守卫
- 周五提醒任务（幂等键 `weeknote:{week}`）
- CLI 与 Web 双入口
