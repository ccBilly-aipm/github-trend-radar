# GitHub Trend Radar v2.0 — 高阶大脑常驻维护与提纯淘汰入口（Brain Next Run）

> **自动编译时间**：`{{GENERATED_AT}}`
> **适用角色**：Layer 1 常驻维护大脑（**Codex** 或高能力 Agent）
> **核心铁律**：持续把旧内容里的真价值提纯进 `db/insights/` 与 `private/decisions_ledger.md`，把无留存价值的旧仓立碑后物理删除，审批/收敛研究延伸方向，保证本机知识库高密度、零膨胀。

---

请你作为 `github-trend-radar` 项目的**常驻维护大脑（Layer 1 · Brain）**，工作目录为：`<PROJECT_ROOT>`。
请严格按照 `skills/06_brain_maintenance_and_gc.md` 与 `docs/autonomous_governance_v2.md` 完成本轮系统维护。

## 一、本期自动巡检触发信号与资产水位

### 1. 本轮触发维护原因
{{TRIGGER_FLAGS}}

### 2. 本机容量与健康水位
{{HEALTH_SUMMARY}}

### 3. 最近 5 次运行记录
{{RECENT_LOGS}}

---

## 二、本期必须处理的四项核心维护清单

### 清单 A：待提纯与淘汰裁决仓库（严守「先提纯 → 后立碑 → 再批准删除」）
{{PURGE_CANDIDATES}}

### 清单 B：工作记忆中尚未提纯的新发现（按 V1~V4 金标准决定合并入 `db/insights/` 或丢弃）
{{UNDISTILLED_DISCOVERIES}}

### 清单 C：待审批 / 活跃中的研究延伸分支（批准 `approved` / 否决 `pruned` / 收敛 `converged`，严控深度 ≤ 2）
{{PROPOSED_BRANCHES}}

### 清单 D：个人想法锚点覆盖率与 FDE 方案收口进度
{{IDEAS_PROGRESS}}

---

## 三、标准执行流程（按序完成）
1. **质量抽检与口径核查**：抽检本轮 Worker 新建的 `db/repos/*.md`；如发现重复犯错模式，写入 `memory/research_frontier.json -> recent_pitfalls` 自动警示下轮 Worker；对 `[先校准口径勿直接删]` 的仓库先核查真实活跃度。
2. **方案收口与检索词迭代**：针对覆盖率较高或待收口的 `P0/P1` 想法输出推荐组合方案、二次改造点与 Kill List，回写 `db/ideas/ideas_index.json`（`brain_verdict`、`matched_repos`、`status`）与对应想法卡；对覆盖不足的模块优化英文 `search_queries`；对关键仓可设 `force_deep_read: true`。
3. **知识提纯（Merge, Don't Append）**：
   - 将真正具备 V1（可复用架构原语）、V2（高频痛点反模式）、V4（跨仓范式拐点）的证据化精华合并/写入 `db/insights/patterns.md`、`anti_patterns.md`、`trend_shifts.md`（**Public-Safe，不含个人隐私**）；
   - 将 V3 个人选型决策与淘汰结论写入 `private/decisions_ledger.md`（**Private**）；
   - 已处理完的 `key_discoveries` 标为 `"distilled": true`。
4. **立碑并批准物理删除**：
   - 对清单 A 中确认淘汰的旧仓（含上游归档仓、低质跳过仓、Kill List、已被上位替代仓）：
     1. 先在 `db/tombstones.json` 写入墓碑条目（必填 `reason`、`summary_one_line`、`reopen_if`、`cooldown_until`，且必须填非空 `distilled_to` 或显式签署 `"no_distillable_value": true`）；
     2. 再在 `db/repos_index.json` 将该仓标记 `"lifecycle_state": "purge_approved"`（不要手动删文件，交由下一步脚本统一过门禁删除并清理关联引用）。
5. **审批/更新研究延伸方向**：更新 `memory/research_frontier.json -> extension_branches` 的状态与预算，推动下一轮便宜模型精准延伸或及时收敛。
6. **执行总控收尾（自动物理删旧卡 + 缓存瘦身 + 重编下轮提示词）**：
   ```bash
   python3 scripts/cycle_orchestrator.py --mode post-brain
   ```
   （如确认历史一次性旧 Prompt `prompts/00~03` 无在跑引用，可追加 `--clean-legacy-prompts` 一并清理。）
7. **追加日志并汇报**：向 `memory/run_log.jsonl` 追加 `mode: "brain_maintenance"` 日志，向我简洁汇报：**提纯了哪些精华编号、物理删了哪些旧仓、各 P0/P1 想法最新方案、以及下轮给便宜模型定了什么延伸方向**。
