# Skill 06: 高阶大脑常驻维护、知识提纯与淘汰治理（brain-maintenance-and-gc）

> **执行主体**：Layer 1 常驻维护大脑（**Codex** 或高能力 Agent）
> **固定入口**：直接读取已自动编译好的 `prompts/runtime/brain_next_run.md`
> **最高原则**：「**先提纯、后立碑、再物理删除**」（Distill → Tombstone → Purge），绝不放任旧低价值卡片堆积，也不在未提纯前盲目丢失精华。

---

## 1. 触发条件（命中任意 1 条即启动）
- 命中 `memory/lifecycle_report.json` 中的任意 `brain_trigger_flags`（新卡 ≥ 8 份 / 待批延伸分支 ≥ 3 条 / 待淘汰仓 ≥ 3 个 / P0 想法覆盖率 ≥ 60% 待收口 / 距上次维护 > 7 天 / 活跃仓逼近 40 份上限 / 熔断器打开）；
- 用户例行每周维护，或手动要求整理旧知识并刷新下轮研究方向。

## 2. 必须读取的输入
1. `prompts/runtime/brain_next_run.md`（已汇总本期触发标志、待淘汰清单、待批分支、未提纯发现与想法覆盖进度）
2. `docs/autonomous_governance_v2.md` 第 3～5 节（V1～V5 价值判定金标准与延伸深度上限）
3. `db/insights/`（`patterns.md`、`anti_patterns.md`、`trend_shifts.md`）与 `private/decisions_ledger.md`
4. `db/tombstones.json` 与 `memory/research_frontier.json`
5. 本期新建卡片与 `distill_pending` 仓库的摘要卡 `db/repos/<owner>__<repo>.md`

---

## 3. 七步标准维护流程

### Step 1：卡片质量抽检与熔断修复
- 抽检近期 Worker 新建的 `db/repos/*.md`：核对有无泛泛科技新闻腔、无证据贴标、跨仓 Issue 串扰或选型边界含糊；
- 若发现系统性失误，向 `memory/research_frontier.json -> recent_pitfalls` 追加 1 条简短红线（会自动注入下轮 `worker_next_run.md`），并在运行日志中注明供架构师下次回访加固脚本。
- 若存在 `recalibrate_first` 仓（如 OpenDigger 缺失导致的 0 分伪影），先核对是否已完成口径校准，**严禁把口径伪影误判为低质量仓直接淘汰**！

### Step 2：P0 / P1 想法方案收口与检索词校准
- 复用 `skills/05_brain_synthesis.md`：对覆盖率达标的 `P0/P1` 想法输出推荐组合方案、二次改造点与 Kill List，回写 `db/ideas/ideas_index.json` 的 `brain_verdict`、`matched_repos`、`status` 与想法卡第 3、4 节；
- 对已连续 2 轮扩搜但未命中理想仓的缺口模块，重写更精准的英文工程检索词；
- 对值得源码级拆解的核心仓，在 `db/repos_index.json` 置 `"force_deep_read": true`。

### Step 3：审批、派生与收敛研究延伸分支（`memory/research_frontier.json`）
- 审阅 Worker 提出的 `status == "proposed"` 分支：
  - 确实延伸到核心痛点且 `depth <= 2` → 改为 `"approved"`，明确 `budget_repos`（2～3 仓）与精准英文 `search_queries`；
  - 偏离主线或已有足够答案 → 改为 `"pruned"`（简注原因）；
- 可结合本轮新发现主动提出 1～2 条 `depth = 1` 的高质量延伸分支，推动便宜模型向纵深持续探索；
- 对已无边际信息增量的旧分支，标为 `"converged"` 并把结论提纯。

### Step 4：高价值知识提纯（核心！按 V1～V5 金标准）
扫描本期新发现（`key_discoveries`）以及所有 `distill_pending` 旧仓库卡、即将毕业的 `synthesized` 旧想法卡，按 **Merge, Don't Append** 铁律提纯：
- **V1 可复用架构原语** → 合并或新增至 `db/insights/patterns.md`（编号 `PAT-xxx`，Public-Safe）；
- **V2 真实高频痛点与反模式** → 合并或新增至 `db/insights/anti_patterns.md`（编号 `ANTI-xxx`，Public-Safe）；
- **V4 跨仓范式拐点**（≥ 2 仓或趋势簇印证）→ 写入 `db/insights/trend_shifts.md`（编号 `SHIFT-xxx`，Public-Safe）；
- **V3 个人选型决策与淘汰理由** → 写入 `private/decisions_ledger.md`（编号 `DEC-xxx`，Private）；
- 提纯完成后，把 `memory/research_frontier.json -> key_discoveries` 中对应条目标为 `"distilled": true`。
- **防垃圾污染原则**：严禁把泛泛简介、过时 Star 快照、纯论文玩具 Demo 搬进 `db/insights/`！

### Step 5：立碑与签发物理删除许可（Distill → Tombstone → Purge）
对每个确认淘汰的旧仓库（如 `upstream_archived`、低质 `skipped`、Kill List、被上位替代或容量挤出仓）：
1. 在 `db/tombstones.json` 的 `items` 中写入一条极简墓碑记录：
   - 必填：`full_name`、`purged_at`、`reason`、`summary_one_line`、`reopen_if`、`cooldown_until`（常规淘汰 +180 天，上游归档 `2099-12-31`）；
   - **硬门禁二选一**：若已提纯知识，填入精确锚点 `distilled_to: ["db/insights/patterns.md#PAT-001"]`；若审阅确认无任何可迁移精华，显式签字 `"no_distillable_value": true`。
2. 在 `db/repos_index.json` 对应条目中设置 `"lifecycle_state": "purge_approved"`（**不要自己手删文件**，交给下一节脚本过门禁统一删除并清理关联引用）。
3. 对已毕业（`synthesized` 超 14 天且结论已写入 `private/decisions_ledger.md`）或 `archived` 超 7 天的旧想法卡，可直接归档或清理对应 `db/ideas/20*.md`。

### Step 6：执行总控收尾（自动物理删除 + 缓存瘦身 + 重编下轮提示词）
在项目根目录运行：
```bash
python3 scripts/cycle_orchestrator.py --mode post-brain
```
（若确认 `prompts/00~03` 等历史一次性旧提示词不再被任何在跑任务引用，可加 `--clean-legacy-prompts` 一并清除。）
- 确认输出中：批准淘汰仓库物理删除 `[OK]`、0 `[BLOCKED]`、`--validate --strict` `[OK]`、`prompts/runtime/worker_next_run.md` 已刷新！

### Step 7：记录日志并向用户交付简明维护报告
向 `memory/run_log.jsonl` 追加一行 `mode: "brain_maintenance"` 日志，汇报：
1. 本轮提纯进 `db/insights/` 与 `private/decisions_ledger.md` 的精华条目编号与一句话要点；
2. 本轮物理删除并立碑的旧仓库清单及释放的容量水位；
3. 本轮审批通过/关闭的延伸分支，以及给下一轮便宜模型准备的新研究方向。
