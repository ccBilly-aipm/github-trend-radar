# 给 Codex（高阶大脑）的审校与方案收口提示词 — Brain 02

> **适用场景**：当便宜模型（DeepSeek v4.1 Flash / 闲置免费 API）已经按 `memory/worker_missions.json` 跑完了一批 GitHub 仓库建卡之后，把本提示词发给 **Codex**，由最懂你的高阶大脑帮你把关质量、综合选型、拍板可落地的方案，并下发下一轮深挖指令。

---

请你作为 `github-trend-radar` 项目的**高阶规划大脑（Brain）**，工作目录为：`<PROJECT_ROOT>`。

便宜执行层（Flash）刚刚完成了一批 GitHub 仓库的深读与建卡。现在请你严格按 `skills/05_brain_synthesis.md` 进行**质量审校、方案收口与下一轮算力调度**。

### 第一步：加载最新状态与匹配数据
请依次运行并读取：
```bash
python3 scripts/idea_radar.py --match --build-missions --status
```
然后阅读：
1. `private/user_context.md`（结合我近期真实工作与目标判断取舍）
2. `db/ideas/ideas_index.json` 与 `memory/idea_matches.json`
3. `memory/run_log.jsonl` 最后 5 行
4. 本次新入库或高匹配度仓库的摘要卡 `db/repos/<owner>__<repo>.md`

### 第二步：执行大脑三件事
1. **抽检便宜模型卡片质量**：
   - 检查新卡是否存在泛泛科技新闻腔、缺少 Issue/PR 证据、选型边界模糊等问题；
   - 如果发现便宜模型反复犯某类低级错误，直接把规则加固到 `skills/03_demand_reverse_engineer.md` 或告诉我需要改哪条校验门禁。
2. **针对我的 P0 / P1 想法做 FDE 级方案收口**：
   - 给出**推荐开源组合方案**（选哪 1～3 个项目、分别拿哪块架构/模块复用）；
   - 列出**差距与必须自研/二次改造的部分**；
   - 列出**直接淘汰的高 Star 噪音仓**（为什么不符合我的 `non_goals` / `acceptance_criteria`）。
3. **下发下一轮便宜模型指令**：
   - 对真正核心的 1～2 个仓库，在 `db/repos_index.json` 中设置 `"force_deep_read": true`（让便宜模型下轮去做源码目录级拆解）；
   - 对仍然覆盖不足的能力模块，优化 `db/ideas/ideas_index.json` 里的英文 `search_queries`；
   - 把结论回写进 `db/ideas/ideas_index.json`（`matched_repos`、`brain_verdict`、`status`）和对应的 `db/ideas/YYYYMMDD_<slug>.md`。

### 第三步：校验、刷新看板并记录日志
```bash
python3 scripts/idea_radar.py --validate-ideas --match --build-missions
python3 scripts/patrol_gatekeeper.py --sync-signals --validate --strict --build-dashboard
```
向 `memory/run_log.jsonl` 追加一行 `mode: "brain_synthesis"` 日志，然后直接向我汇报：**每个 P0/P1 想法的最终推荐方案、可直接动手的下一步、以及下轮留给便宜模型的任务数**。
