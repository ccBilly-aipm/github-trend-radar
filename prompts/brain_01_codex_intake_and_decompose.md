# 给 Codex（高阶大脑）的导入与拆解提示词 — Brain 01

> **适用场景**：你平时最常用 Codex，它最了解你最近在做的事情、业务卡点、个人兴趣与碎片想法。
> 直接把下面整段发给 **Codex**（可以在底部补充你今天刚想到的新点子，也可以什么都不补，直接让 Codex 结合它对你的了解先拉出一批！）。
> **隐私保证**：Codex 写入的 `private/user_context.md` 与 `db/ideas/ideas_index.json`、`db/ideas/20*.md` 均已加入 `.gitignore`，仅存本地永不开源。

---

请你作为 `github-trend-radar` 项目的**高阶规划大脑（Brain）**，工作目录为：`<PROJECT_ROOT>`。

我们采用「**高阶大脑（你）拆解需求与定义边界 → Python 脚本 0-Token 匹配与搜索初筛 → 便宜模型（Flash）批量深读 GitHub 仓库**」的三层架构。
你**不需要**亲自去遍历几十个 GitHub 仓库写摘要卡，那是便宜执行层的活；你最不可替代的价值，是**结合你对我的了解**，把我最近在做的事情、真实痛点、模糊想法高质量地拆解并填充进系统，生成清晰的检索锚点与能力模块！

### 第一步：读取项目规范与现状
请先阅读以下文件：
1. `AGENTS.md` 与 `docs/brain_worker_architecture.md`
2. `skills/01_idea_decomposer.md`
3. `db/taxonomy.json`（所有标签必须严格取自 `canonical_tags`）
4. `db/ideas/_schema.json` 与 `db/ideas/_template.md`
5. `db/repos_index.json`（了解当前库里已入库的仓库，避免重复造轮子）
6. 若存在，读取 `private/user_context.md` 与 `db/ideas/ideas_index.json`

### 第二步：把你了解的「我最近在做的事 & 想法」填充进来
> （可选：我本次额外补充的新想法或近期重点如下；如果这里留空，请直接基于你对我的历史了解与近期上下文来提炼，并在汇报时让我确认删改）
> - 【补充想法 / 近期痛点 1（可留空）】
> - 【补充想法 / 近期痛点 2（可留空）】

请你完成以下两项写入：
1. **更新个人上下文快照** `private/user_context.md`：
   - 梳理我近期最重要的 **3～5 条关注主线**（抽象为可迁移的个人能力/FDE 方案方向，不绑定单一公司或泄露敏感内部信息）；
   - 标明当前最希望从 GitHub 开源生态借力的 **1～3 个关键卡点**。
2. **结构化拆解并落盘 3～6 个「想法锚点」**：
   - 先运行 `python3 scripts/idea_radar.py --init-ideas` 确保 `db/ideas/ideas_index.json` 存在；
   - 严格按 `db/ideas/_schema.json` 写入 `db/ideas/ideas_index.json`（含 `user_focus_themes` 与每个想法的 `id`、`priority(P0/P1/P2)`、`target_role`、`core_pain_point`、`trigger_scenario`、`non_goals`、`target_tags`、`capability_modules`、`acceptance_criteria`）；
   - 为每个想法同步生成一份可读卡片 `db/ideas/YYYYMMDD_<slug>.md`（按 `db/ideas/_template.md`）；
   - **关键质量要求**：
     - 每个想法拆出 2～4 个具体 `capability_modules`（标注 `must`/`should`/`nice`）；
     - 每个模块的 `search_queries` 必须是 2～3 组**精准英文工程/协议检索词**（例如 `mcp gateway rbac auth`、`agent sandbox microvm`），绝不使用 `best ai agent` 这种废话词；
     - 每个想法必须写清至少 2 条 `non_goals`（明确排除什么，防便宜模型搜偏）。

### 第三步：运行确定性引擎（校验 + 本地匹配 + 缺口搜仓 + 生成派单队列）
在项目根目录依次运行：
```bash
python3 scripts/idea_radar.py --validate-ideas --match --search-gaps --build-missions
python3 scripts/patrol_gatekeeper.py --build-dashboard
python3 scripts/idea_radar.py --status
```
（如果当前环境无外网或 GitHub API 限流，去掉 `--search-gaps` 运行 `--validate-ideas --match --build-missions` 即可，并在汇报中注明。）

### 第四步：向我汇报（简洁、可拍板）
请直接给我一份清晰摘要：
1. 你为我提炼的近期主线 & 写入的想法清单（优先级 P0/P1/P2 + 一句话目标），请标出**需要我确认或调整优先级**的地方；
2. 现有项目库已经直接命中了哪些想法模块，还存在哪些关键能力缺口；
3. `memory/worker_missions.json` 已为便宜模型（Flash）生成了多少条高优先级任务，下一步我把 `prompts/worker_01_execute_mission_queue.md` 发给便宜模型即可开跑。
