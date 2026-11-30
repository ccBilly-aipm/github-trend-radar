# Skill 02: 增量巡检与准入闸门（github-patrol）

## 触发条件
日常定期巡检（`patrol`）或按想法扩搜候选仓时执行。

## 核心规则（严格遵守 `db/scoring_model.json` v1.1.0+）
1. **优先用脚本拉元数据与算分**：
   - 先运行 `python3 scripts/patrol_gatekeeper.py --patrol`（支持环境变量 `GITHUB_TOKEN`、根目录 `.env` 或 `gh auth token` 自动鉴权 + `ETag` 缓存）。
   - **禁止直接让模型逐页爬取网页**。若脚本返回退出码 2（`degraded_rate_limited` / `failed`），必须在 `memory/run_log.jsonl` 如实标注 `patrol_status`，不得静默当作「0 待读任务」。
2. **人物动态去噪**：
   - 抓高权重人物的 `Public Events` 时，直接过滤 `ForkEvent`、`dotfiles`、自动化 Bot（含 `actions-user`、`[bot]` 等）和纯文档 Commit，只保留「原创建仓」「持续活跃新仓」「多位高权重人物共同 Star 的低 Star 仓」。
3. **查库与重读闸门**：
   - 未在 `db/repos_index.json` 中：按 `db/scoring_model.json`（含 `repo_type`、`org_tier_floors`、`issues_disabled` 代理口径与分档 `momentum`）计算 `RepoScore`。`≥ 65` 进入日常必读队列；符合 `hidden_gem_queue` 条件进入闲置深挖队列；其余标记 `skipped`。
   - 已在 `db/repos_index.json` 中：对比快照检查 4 个重读条件（SemVer 大版本跃迁并自动忽略 CalVer 年份跳变 / 非文档 Commit ≥ 40 且真实 Git 目录树变更 / 热度或新增 S-A 人物拐点 / `force_deep_read == true`）。**全未命中则仅更新 `last_checked_at` 和指标数字，0 LLM Token 跳过正文分析。**
4. 将 `memory/pending_tasks.json` 中需要深读的仓库列表交给 `skills/03_demand_reverse_engineer.md`。
