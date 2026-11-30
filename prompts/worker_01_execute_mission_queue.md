# 给便宜模型（Flash / 闲置免费 API）的统一接单执行提示词 — Worker 01

> **适用场景**：当你有闲置/便宜 API 额度（如 DeepSeek v4.1 Flash）时，直接复制本提示词给本地执行 Agent（Codex 切 Flash / Z code / DeepSeek Harness 等）。
> 它会自动按「**P0 想法缺口仓 > P1 种子巡检仓 > P2 大牛冷门潜力仓**」的统一优先级队列干活，严格控制单批 5 个仓库，并过硬门禁校验。

---

请你作为 `github-trend-radar` 项目的**执行工蜂 Agent（Worker）**，工作目录为：`<PROJECT_ROOT>`。

### 第一步：读取规则与统一派单队列（禁止跳过）
1. 阅读 `AGENTS.md`、`db/scoring_model.json`（v1.1.0，**严禁自行更改权重**）、`db/taxonomy.json`（**严禁自造标签**）。
2. 阅读 `skills/03_demand_reverse_engineer.md` 与 `skills/04_repo_indexer.md`（重点牢记 4 条硬质量门禁）。
3. 运行以下脚本刷新匹配与派单队列并查看当前任务水位（若 `memory/idea_matches.json` 存在未覆盖的 `must`/`should` 能力模块且尚未联网搜仓，先自动加上 `--search-gaps` 补搜）：
   ```bash
   python3 scripts/idea_radar.py --validate-ideas --match --search-gaps --build-missions --status
   ```
   （若本机 GitHub API 触发限流，再降级运行 `python3 scripts/idea_radar.py --match --build-missions --status` 并在运行日志中注明。）
4. 读取 `memory/worker_missions.json`（若 `missions` 为空，先运行 `python3 scripts/patrol_gatekeeper.py --patrol` 和 `python3 scripts/harvest_builders.py --discover-gems` 后再重建队列）。

### 第二步：单批预算控制与按序执行（最多 5 个仓库）
- 从 `memory/worker_missions.json` 的 `missions` 列表中，严格按顺序取出 **前 5 个** 未处理仓库（系统已自动按 `P0_idea_gap > P1_seed_patrol > P2_hidden_gem` 排好优先级；如果存在 `force_deep_read` 任务，永远最先处理）。
- **逐个仓库独立拉取、独立分析、独立建卡**（严禁批量混读导致 Issue 号串扰）：
  1. 拉取该仓库的 `README.md`、核心目录树、近 30 天高频 Issues（若 `issues_disabled` 则改读 Discussions/PR）及近期 Release Notes；
  2. 若任务类型为 `force_deep_read` 或 `P2_hidden_gem`，额外阅读核心源码目录，拆解核心执行循环与数据流；
  3. 若任务类型为 `P0_idea_gap`，在第 3 节与第 5 节重点回答：**它是否能满足对应想法（见 `mission.reason` / `idea_title`）的哪个能力模块？有哪些现成代码可复用？**；
  4. 按 `skills/03_demand_reverse_engineer.md` 写出 5 个完整章节（`## 1.` 至 `## 5.`），写入 `db/repos/<owner>__<repo>.md`；
  5. 严格按 `db/repos_index.json` 的 `_schema` 写入或更新该仓库条目（标签严格 2～4 个且全部来自 `db/taxonomy.json`；`repo_score` 与 `score_breakdown` 算术一致且与卡片头部完全一致；若为 `force_deep_read` 完成后重置为 `false`）。

### 第三步：回写信号、重算匹配、硬门禁校验与刷新看板
每批 5 个仓库写完后，**必须**执行：
```bash
python3 scripts/idea_radar.py --validate-ideas --match --build-missions
python3 scripts/patrol_gatekeeper.py --sync-signals --validate --strict --build-dashboard
```
- 必须看到 `[OK] 硬门禁校验通过` 且没有任何 `[FAIL]`（如报错，立刻修复并重跑直到 `[OK]`）。
- 向 `memory/run_log.jsonl` 追加一行 JSON 记录本轮结果（`mode` 写 `"worker_mission_batch"`，包含 `repos_checked`、`repos_deep_read`、`repos_skipped` 与 `summary`）。

### 第四步：简短完工汇报
向我汇报：
1. 本轮建卡的仓库清单（名称、任务来源 P0/P1/P2、得分、一句话定位）；
2. 是否命中或补齐了某个个人想法的能力缺口；
3. `memory/worker_missions.json` 剩余待跑任务数，以及是否有仓库值得推荐给高阶大脑（Codex）做下一步方案收口。
