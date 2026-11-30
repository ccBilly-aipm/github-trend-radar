# Skill 01: 高阶大脑需求填充与想法拆解（idea-decomposer）

> **执行主体**：高阶规划大脑（**Codex** 或 Pro 级强模型）——不要交给低配 Flash 模型执行模糊需求拆解。

## 1. 触发条件
- 首次启动：由最了解用户的 Codex 将用户近期在做的事情、反复遇到的痛点与想探索的方向批量沉淀为想法锚点；
- 日常增量：用户提出新点子、业务新需求、或在 `db/ideas/` 中新增了原始想法文件；
- 定期刷新：用户近期关注重心变化，需要调整想法优先级（`P0`/`P1`/`P2`）或归档已完成想法。

## 2. 核心原则（大脑的职责边界）
1. **不绑定单一雇主，沉淀可迁移能力**：把具体工作场景抽象成通用的 **FDE 能力问题**（如「企业级多格式文档解析与权限隔离 RAG」「跨端常驻 Agent 审批与回滚机制」），私人细节留在 `private/user_context.md`，结构化检索能力放进 `db/ideas/`。
2. **先定义「非目标（non_goals）」与「验收标准」**：便宜模型最容易搜出一堆花哨但不能用的 Demo；大脑必须写清「不要什么」和「怎样算可复用」（例如：必须开源可自托管、有真实代码而非纯 Prompt 模板、近 30 天有活跃提交）。
3. **严格遵守标准标签词典**：所有 `target_tags` 与每个能力模块的 `tags` 必须严格取自 `db/taxonomy.json` 的 `canonical_tags`，禁止自造标签。
4. **只拆解与定义，不替便宜模型做体力巡检**：大脑把「想法卡 + 结构化 JSON + 检索词矩阵」落盘并校验通过即可，后续大量仓库拉取、阅读与建卡交由 `scripts/idea_radar.py` 与便宜模型队列执行。

## 3. 标准执行步骤

### Step 1：读取上下文与规则
1. 读取 `db/taxonomy.json`（受控标签词典）与 `db/ideas/_schema.json`（想法索引 Schema）。
2. 读取 `private/user_context.md`（若存在）与 `db/ideas/ideas_index.json`（若不存在，先运行 `python3 scripts/idea_radar.py --init-ideas`）。
3. 浏览 `db/repos_index.json` 中已入库项目的 `tags` 与 `one_liner`，避免把已有明显方案当成未知领域。

### Step 2：提炼与更新用户近期上下文（私有）
将你了解到的用户近期在做的项目、技术关注主线、当前能力短板与高频痛点，简明写入/更新至 `private/user_context.md`（永不开源），明确：
- 近期 3～5 条核心主线（`user_focus_themes`）
- 当前最需要外部开源参考的 1～3 个关键卡点

### Step 3：将每个需求/想法拆解为可执行的「想法锚点」
对每条需求/想法，拆出以下结构化字段并写入 `db/ideas/ideas_index.json`（`items[idea_id]`）和对应的 Markdown 卡片 `db/ideas/YYYYMMDD_<slug>.md`（参照 `db/ideas/_template.md`）：
1. **定位四要素**：`target_role`（目标角色）、`core_pain_point`（核心痛点）、`trigger_scenario`（触发场景）、`summary`（一句话目标）。
2. **边界与验收**：`non_goals`（至少 2 条明确排除项）、`acceptance_criteria`（2～4 条选型硬标准）。
3. **能力模块拆解（`capability_modules`，2～5 个）**：
   - 每个模块标明优先级：`must`（核心必备）/ `should`（强烈加分）/ `nice`（锦上添花）。
   - 每个模块绑定 1～3 个标准 `tags`（来自 `db/taxonomy.json`）。
   - 每个模块提供 2～3 条**高精度英文 GitHub 检索词**（`search_queries`）：
     - 必须用工程术语、架构词、协议名（如 `mcp gateway auth rbac`、`sqlite agent memory compaction`、`sandboxed code execution docker`）；
     - 禁止使用空泛词（如 `best ai tool`、`agent framework`）；
     - 给出 `exclude_terms`（如 `awesome`、`tutorial`、`course`、`prompt-list`）。

### Step 4：运行确定性校验、本地匹配与缺口派单
写入完成后，在项目根目录执行：
```bash
python3 scripts/idea_radar.py --validate-ideas --match --build-missions
python3 scripts/patrol_gatekeeper.py --build-dashboard
```
（若当前环境联网且需要立即从 GitHub 拉取未覆盖模块的候选仓，额外加上 `--search-gaps`。）

### Step 5：向用户交付简洁摘要
输出：
1. 本次新增/更新的想法清单（含优先级 `P0/P1/P2` 与核心能力模块）；
2. 库内已直接命中的项目与覆盖率；
3. 已自动生成并排入 `memory/worker_missions.json` 的缺口任务数量（方便下一步一键交给便宜模型去跑）。
