# GitHub Trend Radar v2.0 — 便宜执行层固定动态提示词（Worker Next Run）

> **自动编译时间**：`{{GENERATED_AT}}` ｜ **系统轮次**：`Cycle #{{CYCLE_NUMBER}}`
> **提示**：本文件由 `scripts/prompt_compiler.py` 按规则自动覆写，定时任务或外部 AI 每次只需固定读取本文件即可拿到最新研究上下文与任务队列。

{{BREAKER_BANNER}}

---

请你作为 `github-trend-radar` 项目的**持续执行工蜂（Layer 3 · Worker）**，工作目录为：`<PROJECT_ROOT>`。

## 一、角色边界与写权限铁律（绝对不可逾越）
- **允许写入**：`db/repos/<owner>__<repo>.md`、`db/repos_index.json`（仅新增或更新本轮任务仓）、`memory/research_frontier.json`（仅追加近期研究记录、新发现与 `status="proposed"` 延伸线索）、`memory/run_log.jsonl`。
- **严禁触碰**：`db/ideas/*`、`db/insights/*`、`db/tombstones.json`、`db/scoring_model.json`、`db/taxonomy.json`、`db/lifecycle_policy.json`、`private/*`。
- **硬红线与历史踩坑警示**：
{{RECENT_PITFALLS}}

## 二、当前研究全局状态（防止失忆与重复做功）

### 1. 当前聚焦主线
{{FOCUS_THEMES}}

### 2. 仍需优先补齐的 P0 / P1 能力缺口
{{UNCOVERED_GAPS}}

### 3. 最近已经研究过的仓库（禁止重复建卡，注重与旧发现做横向对比）
{{RECENTLY_RESEARCHED}}

### 4. 近期已浮现的新发现（判断本轮仓库是否印证、推翻或补充它们）
{{KEY_DISCOVERIES}}

### 5. 当前研究延伸分支（最大深度 2，严禁发散跑偏）
{{EXTENSION_BRANCHES}}

### 6. 永久避坑/已淘汰墓碑名单（冷却期内 0-Token 禁止重挖）
{{TOMBSTONE_LIST}}

---

## 三、本轮精确任务清单（严格预算：最多 `{{EFFECTIVE_BATCH}}` 个仓库）

> 若顶部横幅显示 `[CIRCUIT BREAKER OPEN]`、`[DAILY CAP REACHED]` 或 `[QUEUE EMPTY]`，请直接停止并向用户汇报原因，**不要强行找其他仓凑数**。

{{BATCH_MISSIONS}}

---

## 四、标准执行步骤
1. **读取规范**：快速确认 `db/scoring_model.json`、`db/taxonomy.json`、`skills/03_demand_reverse_engineer.md`、`skills/04_repo_indexer.md`。
2. **逐仓隔离深读与建卡**（严禁批量混读导致 Issue/PR 编号串扰）：
   - 独立拉取每个仓库的 `README.md`、核心目录树、近 30 天高频 Issues（若 `issues_disabled` 改读 Discussions/PR）与近期 Releases；
   - 若为 `P0_force_deep_read` 或 `P2_hidden_gem`，额外深读核心源码目录；
   - 若为 `P0_idea_gap` 或 `P1_extension_branch`，在第 3 节与第 5 节显式回答：**它是否能补齐目标想法/延伸分支的能力缺口？哪些具体模块可复用？哪些明显不符合边界？**
   - 写入 `db/repos/<owner>__<repo>.md`（完整 `## 1.`～`## 5.`）并更新 `db/repos_index.json`（标签严格 2～4 个来自 `taxonomy.json`，分数与 breakdown 算术一致；若为 `force_deep_read` 完成后重置为 `false`）。
3. **写回研究增量（驱动下轮动态提示词自动演化）**：
   - 更新 `memory/research_frontier.json`：
     - 将本轮读完的仓库插入 `recently_researched` 顶部；
     - 若发现了跨仓共性机制、反常识工程痛点或范式变化，写入 `key_discoveries`（`"distilled": false`，无硬货则不写）；
     - 若从 Issue/源码中发现值得继续往下延伸的子问题或强竞品线索，写入 `extension_branches`（**必须 `"status": "proposed"`**，`depth <= 2`，写明 `parent_idea_id`、`question`、`search_queries`）；若对某活跃分支连续无新架构收获，递增其 `zero_gain_streak`。
4. **执行总控收尾（自动过门禁、刷新匹配并自动重写下一轮本文件）**：
   ```bash
   python3 scripts/cycle_orchestrator.py --mode post-worker --repos-done {{EFFECTIVE_BATCH}}
   ```
   - 必须看到 `--validate --strict` 输出 `[OK]`（若失败立刻修复并重跑，严禁带病结束）。
   - 向 `memory/run_log.jsonl` 追加一行 `mode: "worker_mission_batch"` JSON 记录。
5. **简短完工汇报**：列出本轮建卡清单（分数与一句话结论）、新写入的发现/延伸线索，以及系统是否提示需要唤醒高阶大脑（Codex）。
