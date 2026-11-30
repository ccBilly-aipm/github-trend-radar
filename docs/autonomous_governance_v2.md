# GitHub Trend Radar v2.0 — 自治演化、价值提纯与全生命周期治理规范

> **版本**：`v2.0.0`（2026-11-28）
> **定位**：本文件是 `github-trend-radar` 长期无人值守/半自动持续运行的「最高运行宪法」。它定义了**四层 AI 协同分工、动态提示词演化规则、价值判定与提纯标准、旧资产物理淘汰与防复读机制、本机磁盘防膨胀硬上限、多 Agent 并发安全与架构师定期回访迭代闭环**。
> **唯一数值配置源**：所有阈值、上限、周期天数均集中定义在 `db/lifecycle_policy.json` 与 `db/scoring_model.json`，任何 Agent 不得私自修改硬编码阈值。

---

## 1. 四层自治治理体系（从「三层手动接力」升级为「四层自演化闭环」）

| 层级 | 担当角色 | 核心职责 | 唤醒节奏 | 绝对禁止行为 |
| :--- | :--- | :--- | :--- | :--- |
| **Layer 0 · 规则架构师（Architect）** | Pro 级强模型（定期回访巡检官） | ① 制定并迭代全局规则、评分公式、价值判定标准与门禁；② 审读 `prompts/runtime/architect_audit_packet.md` 诊断系统级偏差（规则漏洞、提示词漂移、熵增失控、评分失真）；③ 升级 `scripts/`、`skills/`、`db/lifecycle_policy.json`、`db/scoring_model.json` | 每跑满 **20 仓** 或每 **2 周**，由用户主动唤回巡检 | 不参与日常单仓阅读与常规批处理 |
| **Layer 1 · 常驻维护大脑（Brain）** | **Codex**（或其他高能力 Agent） | ① 维护 `private/user_context.md` 与 `db/ideas/`；② 审校便宜模型卡片质量与 FDE 方案收口；③ **审批/派生/收敛研究延伸分支**；④ **执行价值裁决：将旧仓/旧想法中有价值的知识提纯到 `db/insights/` 与 `private/decisions_ledger.md`，签发 `db/tombstones.json` 与 `purge_approved` 批准物理删除** | 命中任一 Brain 触发阈值（见第 5 节）或每周一次 | 不亲自批量爬几十个仓库写基础卡；不绕过提纯直接删有证据的老卡；不私改评分权重公式 |
| **Layer 2 · 确定性引擎与调度器（Engine & Scheduler）** | 零依赖 Python 脚本 + macOS `launchd` / `cron` | ① 0-Token 全库巡检（种子仓 + 非种子活跃仓）、冷门发现、本地匹配、缺口搜仓与派单；② **文件锁 + 原子写防并发冲突 + 失败熔断**；③ **运行态垃圾自动清理**（瘦身 `etag_cache.json`、滚动压缩 `run_log.jsonl`）；④ 量化计算 `RetentionScore` 与淘汰候选；⑤ **自动编译固定路径动态提示词** `prompts/runtime/*.md` | 每日定时自动运行 `cycle_orchestrator.py --mode daily-engine` + 每次 Worker/Brain 结束后触发收尾钩子 | 不做主观业务取舍；绝不未经 Brain 审批擅自物理删除有内容的历史仓库卡 |
| **Layer 3 · 持续执行工蜂（Worker）** | **DeepSeek v4.1 Flash** / 闲置免费 API | ① 由定时任务或外部 AI 固定读取 `prompts/runtime/worker_next_run.md` 启动；② 按单批预算（默认 5 仓）逐仓独立深读建卡；③ **回写结构化增量发现（`key_discoveries`）与建议延伸线索（`proposed` 分支）到 `memory/research_frontier.json`**；④ 调用 `cycle_orchestrator.py --mode post-worker` 过硬门禁并自动更新下轮提示词 | 每日定时或闲置额度触发（受每日上限与熔断保护） | **严禁**修改 `db/ideas/`、`db/insights/`、`db/tombstones.json`、`db/scoring_model.json`、`db/taxonomy.json`、`db/lifecycle_policy.json`；严禁未批先扩深挖 3 级分支 |

---

## 2. 文件写所有权矩阵与防并发冲突协议

多个 AI（Codex、DeepSeek、定时任务）共享同一个本地目录时，必须用**域隔离 + 文件锁 + 原子写**防止互相覆盖脏数据：

### 2.1 写所有权矩阵（Write Ownership）

| 目录 / 文件 | 唯一合法写入者 | 备注 |
| :--- | :--- | :--- |
| `db/scoring_model.json`、`db/taxonomy.json`、`db/lifecycle_policy.json`、`scripts/*.py`、`skills/*.md`、`prompts/templates/*.md` | **Layer 0（Architect）** | 规则层宪法，Brain/Worker 只读（Brain 可在日志中提修改建议） |
| `private/user_context.md`、`private/decisions_ledger.md`、`db/ideas/*`、`db/insights/*`、`db/tombstones.json` | **Layer 1（Brain / Codex）** | 需求、提纯知识与淘汰审批权归大脑 |
| `db/repos/<owner>__<repo>.md` | **Layer 3（Worker 创建/更新）**；**Layer 2（Engine 仅按 Brain 批准物理删除）** | 单仓隔离，严禁跨仓混写 |
| `db/repos_index.json` | Worker（新增/更新本次任务仓）；Brain（更新 `force_deep_read`、`lifecycle_state`、`linked_ideas`）；Engine（刷新快照/分数/清理已批准删除项） | 统一使用 `atomic_save_json` 写入 |
| `memory/research_frontier.json` | Worker（仅追加 `recently_researched`、`key_discoveries` 与 `status=proposed` 分支）；Brain（审批 `approved` / 关闭 `converged`/`pruned`）；Engine（裁剪窗口、刷新触发标记与熔断状态） | 严禁 Worker 自行把分支改为 `approved`（除非命中确定性高置信规则） |
| `memory/etag_cache.json`、`memory/pending_tasks.json`、`memory/idea_matches.json`、`memory/worker_missions.json`、`memory/lifecycle_report.json`、`memory/run_log_rollup.json`、`dashboard/*.js`、`prompts/runtime/*.md` | **Layer 2（Engine 独占派生）** | 纯派生文件，禁止人工或 AI 手改 |

### 2.2 并发锁与熔断机制
1. 总控通过 `fcntl.flock` 独占 `memory/.radar.lock`。持锁进程结束后内核释放锁，文件保留。遇到活跃持锁者返回退出码 3。升级时会检查旧格式锁的 PID，对缺少可用 PID 的旧锁按 `lock_stale_minutes` 等待。
2. 核心 JSON 在目标文件所在目录建立本次写入专用的临时目录，写完并同步后用 `os.replace` 原子替换目标。

独立扫描、旧锁迁移及收尾重试见[故障记录与验收结果](post_worker_lifecycle_recovery.md)。

3. **三道硬熔断（Circuit Breakers）**：
   - **预算熔断**：Worker 单批最多 **5 仓**、单日累计最多 **15 仓**；派单队列为空时 0 Token 立即退出，绝不强行凑垃圾仓。
   - **质量熔断**：连续 **2 次** `--validate --strict` 失败，自动打开熔断器 `circuit_breaker.open = true`，暂停定时 Worker 拉起，强制要求 Brain/Architect 排查。
   - **容量熔断**：当活跃 `db/repos/*.md` 达到硬上限的 **90%**（默认 ≥ 36 / 40 份）时，Engine 自动暂停派发 `P2_hidden_gem` 新仓，并在 `brain_trigger_flags` 置 `capacity_limit_reached`，逼迫系统**先提纯淘汰、腾出空间，再继续扩库**！

---

## 3. 核心规则：什么是有价值的？（两阶段价值判定与提纯法则）

本项目绝不做“囤积型爬虫仓库”。对本机存量内容的治理，遵循**两道正交闸门 + 一条铁律**：

> **铁律：先提纯、后立碑、再物理删除（Distill → Tombstone → Purge）。**
> 没有留存价值的旧仓不允许赖在 `db/repos/` 里占空间；但删之前，里面真正可迁移的工程精华必须抽进 `db/insights/`，并把淘汰理由写入 `db/tombstones.json` 永久防止重挖。

### 3.1 闸门一：持续追踪价值（`RetentionScore`，决定仓库卡是否继续留在 `db/repos/`）

运行 `python3 scripts/lifecycle_scan.py --scan` 可独立生成 `memory/lifecycle_report.json`。管理入口 `python3 scripts/lifecycle_manager.py --scan` 也支持单独扫描。引擎对 `db/repos_index.json` 中每个仓库计算 **0～100 分的留存价值分**。

$$\text{RetentionScore} = R_{\text{idea}}(40) + R_{\text{eco}}(30) + R_{\text{graph}}(20) + R_{\text{fresh}}(10)$$

1. **$R_{\text{idea}}$ · 需求锚定分（最高 40 分）**：
   - 命中 `P0` 活跃想法（在 `matched_repos` 或 `brain_verdict` 推荐方案中）= **40 分**；
   - 命中 `P1` 活跃想法 = **28 分**；
   - 命中 `P2` 活跃想法 = **15 分**；
   - 未命中任何活跃想法 = **0 分**。
2. **$R_{\text{eco}}$ · 生态质量分（最高 30 分）**：
   - `repo_score * 0.30`（复用防刷榜四维得分）。
3. **$R_{\text{graph}}$ · 标杆与趋势簇锚点分（最高 20 分）**：
   - 属于 `db/seeds.json` 活跃标杆仓 = **20 分**；
   - 处于 `hidden_gem_queue` 且入库未满 `hidden_gem_grace_days`（45 天观察保护期）= **15 分**；
   - 支撑当前任一活跃「新兴趋势簇（权重和 ≥ 6.0）」= **10 分**；
   - 其余 = **0 分**。
4. **$R_{\text{fresh}}$ · 近期演化鲜度（最高 10 分）**：
   - 近 30 天内有新读/实质演化 = **10 分**；31～60 天 = **5 分**；> 60 天无变化 = **0 分**。

**分级处置与 4 条硬淘汰规则（Hard Purge Triggers）**：
- **保留活跃（`active`）**：`RetentionScore ≥ 55` 或处于 `grace_period_days`（新入库 14 天保护期）内，且未触发硬淘汰。
- **降级观察（`watch`）**：`40 ≤ RetentionScore < 55`（提示 Brain 复核）。
- **进入待提纯淘汰（`distill_pending`）**——命中以下**任一条**即自动标记：
  1. **上游已归档（`upstream_archived`）**：项目已停止维护（如 `bytedance/ui-tars-desktop`），**绝对不具备持续追踪价值**，必须提纯其历史设计遗产后删卡立碑！
  2. **低质/低活跳过仓**：`status == "skipped"` 且 `repo_score < 55` 且未命中任何活跃想法（非数据口径缺失伪影，如确认 `opendigger_missing` 尚未复核则先校准再判）。
  3. **大脑明确淘汰/已有上位替代**：Brain 在审校中写入 `Kill List` 或标注 `superseded_by`（例如某方面被更强开源项目完全覆盖）。
  4. **超期冷宫仓**：非活跃种子仓、入库超过 `stale_days_threshold`（45 天）、未命中任何活跃想法且 `RetentionScore < 40`。
  5. **容量挤出（LRU-Value Eviction）**：当活跃仓库卡超过硬上限（40 份）时，自动将 `RetentionScore` 最低的非保护仓推入 `distill_pending`，直至回到上限以内。

### 3.2 闸门二：可迁移知识价值（5 条提纯金标准 V1～V5，决定删除前抽什么进 `db/insights/`）

当仓库卡或旧想法进入 `distill_pending` 时，**Brain（Codex）** 必须按以下 **5 条金标准**做语义提纯——**只有同时满足「脱离该具体仓库后依然有用」+「有代码路径/Issue 编号/真实指标作证」的内容，才允许进入知识提纯层**：

| 价值类型 | 判定标准（必须答得出具体机制与证据） | 沉淀目标文件 | 公私属性 |
| :--- | :--- | :--- | :--- |
| **V1 · 可复用架构原语** | 可直接迁移到其他系统的模块设计、协议模式、状态机、缓存键设计、安全硬化清单（例：分级缓存键防止重复 OCR/Embedding；本地 Agent Server 鉴权与沙箱隔离范式） | `db/insights/patterns.md`（编号 `PAT-xxx`） | Public |
| **V2 · 真实高频痛点与反模式** | 来自高频 Issue/PR 的行业共性深坑、常见错误架构假设、看似可行实则踩雷的边界（例：SSE 工具调用断帧、高星 Demo 生产不可用原因） | `db/insights/anti_patterns.md`（编号 `ANTI-xxx`） | Public |
| **V3 · 选型裁决与淘汰条件** | 「在 X 场景下为什么选 A 弃 B，以及什么条件下 B 会翻盘」——避免数月后重复调研 | `private/decisions_ledger.md`（个人决策） + `db/tombstones.json`（公开淘汰锚点） | Private / Public 分离 |
| **V4 · 跨仓范式拐点信号** | ≥ 2 个独立项目或多位 S/A 级开发者同时收敛的新工程范式（例：企业 RAG → RAG + Agent + 自维护 Wiki + 沙箱 Skills） | `db/insights/trend_shifts.md`（编号 `SHIFT-xxx`） | Public |
| **V5 · 高复用检索词与评测样例** | 验证过能高信噪比捞出好项目的英文组合检索词，或跨项目通用的验收测试用例 | 回写 `db/ideas/` 或 `db/taxonomy.json` 演进建议 | Private / Public |

**明确判定为「低价值噪音（直接删，严禁提纯）」的 5 类垃圾**：
1. 泛泛的 README 宣传语、项目简介、过时的 Star/Fork 绝对数字快照；
2. 已被更新版本或更优上位项目完全替代的旧实现细节；
3. 纯学术论文一次性复现脚本、无工程复用价值的玩具 Demo（留一行 `tombstones.json` 即可删卡）；
4. 一次性环境波动/网络超时日志；
5. 超过 60 天无新信号且不关联任何活跃仓库的边缘 B 级人物。

### 3.3 永久防复读墓碑（`db/tombstones.json`）与物理删除硬门禁

1. **为什么必须立碑**：如果直接删掉 `db/repos/foo__bar.md`，下周 `idea_radar.py --search-gaps` 或 `harvest_builders.py --discover-gems` 又会把 `foo/bar` 从 GitHub 搜回来让 Flash 重读一遍！
2. **墓碑极轻量**：每个已删仓库在 `db/tombstones.json` 仅占 ~200 字节（`purged_at`、`reason`、`distilled_to`、`no_distillable_value`、`reopen_if`、`cooldown_until`）。
3. **源头 0-Token 拦截**：`patrol_gatekeeper.py`、`idea_radar.py`、`harvest_builders.py` 均先查 `db/tombstones.json`，命中冷却期内记录直接跳过。
4. `lifecycle_manager.py --apply-approved` 核验仓库的批准标记、墓碑原因和提纯记录（`distilled_to` 或 Brain 签署的 `no_distillable_value: true`）。通过后，现存的卡片移入 macOS 废纸篓，脚本再移除索引。独立扫描只把批准项列在报告中。

---

## 4. 全本机资产清理与防膨胀硬上限（Zero Local Bloat）

| 资产类型 | 硬上限 / TTL | 自动清理方式 |
| :--- | :--- | :--- |
| `memory/etag_cache.json` | **≤ 2.0 MB**；TTL **14 天**；**严禁缓存** `/compare/`、`/commits/`、`/issues?`、`/search/`、`/events/` 等大体积/一次性端点 | `github_api.py` 源头过滤 + `lifecycle_manager.py --gc-runtime` 自动瘦身 |
| `memory/run_log.jsonl` | 活跃明细最多 **60 行** | 超限由 `--gc-runtime` 按月聚合为统计摘要写入 `memory/run_log_rollup.json` 并截断旧行 |
| `db/repos/*.md` & `db/repos_index.json` | 活跃仓上限 **40 份** | `lifecycle_manager.py --scan` 算留存分推 `distill_pending` → Brain 提纯批准 → `--apply-approved` 物理删除 |
| `db/builders_index.json` | 上限 **120 人**；`recent_signals_30d` 严守 30 天窗口 | S 级 / `manual_lock` 永驻；A 级 90 天不活跃降 B；B 级 60 天无信号且无活跃关联仓物理清除 |
| `db/ideas/20*.md` | 已 `synthesized` 满 14 天或 `archived` 满 7 天 | Brain 将最终选型沉淀入 `private/decisions_ledger.md` 后物理删旧想法卡 |
| `prompts/` 目录 | 禁止不断新建 `04_`, `05_` 一次性文件 | `prompts/templates/` 存长期模板；`prompts/runtime/` **固定 3 个文件就地覆写**；历史一次性旧 Prompt 经 `--clean-legacy-prompts` 清除 |
| 运行时队列（`worker_missions.json` / `idea_matches.json` / `discovered_candidates.json`） | 各上限 **25～30 条** | 每轮全量覆写，绝不追加历史垃圾 |

---

## 5. 研究前沿演化与动态提示词更新规则（Research Frontier & Prompt Compiler）

解决「定时任务指向固定提示词，但提示词内容需要按研究进度、新发现和延伸方向持续演化」的核心设计：

### 5.1 固定入口 + 自动编译（Fixed Path, Living Content）
- 定时任务或其他外部 AI 永远只需要调用**固定路径**：
  - 便宜模型执行入口：`prompts/runtime/worker_next_run.md`
  - 高阶大脑维护入口：`prompts/runtime/brain_next_run.md`
  - 架构师巡检体检包：`prompts/runtime/architect_audit_packet.md`
- 这 3 个文件均由 `scripts/prompt_compiler.py` 根据模板（`prompts/templates/`）+ 实时状态（`memory/research_frontier.json` + `worker_missions.json` + `idea_matches.json` + `lifecycle_report.json` + `run_log.jsonl`）**自动覆写编译**。

### 5.2 研究状态机 `memory/research_frontier.json` 演化规则
1. **最近研究了什么（`recently_researched`，滑动窗口最多 15 条）**：
   - Worker 每完成一批仓库，把读过的仓库、一句话核心发现、对应想法/分支写入此窗口；自动注入下轮提示词的「已研究区」，防止失忆或重复分析。
2. **新发现了什么（`key_discoveries`，滑动窗口最多 12 条）**：
   - Worker 在深读中若发现**跨仓共性机制、高频反常识痛点、新兴协议/关键竞品仓**，写一条结构化 discovery（带 `source_repos`、`evidence`、`distilled: false`）。
   - 当 Brain 将某条 discovery 提纯进 `db/insights/` 后标为 `distilled: true`，随后自然滑出工作记忆窗口。
3. **如何往下延伸（`extension_branches`，活跃分支最多 8 条）**：
   - **提出（`proposed`）**：Worker 读完旧仓后若发现值得延伸的子问题或强相关冷门仓，**只能**将其写入 `extension_branches` 且设 `status: "proposed"`（附 `parent_idea_id`、`origin_discovery`、`question`、`search_queries`、`depth`）。
   - **准入（`approved`）**：
     - 常规路径：由 Brain（Codex）在维护周期审校并批准为 `approved`（或直接否决为 `pruned`）；
     - 有限自推进路径（仅限 `depth == 1`）：若分支直接挂靠在 `P0` 活跃想法的未覆盖 `must` 模块，且单分支预算 `budget_repos ≤ 2`，Engine 可标记为 `auto_eligible`，供下轮探索而不必干等一周。
   - **防发散硬上限**：
     - **最大深度 `max_depth = 2`**（Idea → 1 级延伸问题 → 2 级实现验证；禁止 3 级无限发散！）；
     - **单分支预算 `budget_repos ≤ 3`**（每条延伸分支最多消费 3 个仓库）。
4. **何时收敛停止（4 条 Convergence Stop 规则）**：
   - 对应想法覆盖率 ≥ `85%` 且已有 ≥ 2 个高匹配仓 → 停止对该想法扩搜，转为待 Brain 收口；
   - 某延伸分支连续读完 `2` 个仓库无新架构增量（`zero_gain_streak >= 2`）→ 自动置 `converged`，停止延伸；
   - 达到 `max_depth = 2` 且预算用尽 → 置 `converged`；
   - 对应母想法已被 `synthesized` 或 `archived` → 关联分支全部关闭。
   - 已收敛或否决的分支按关闭时间保留最近记录，保留数量与活跃分支上限相同。两组分别计数，Worker 提示词只列活跃分支。自动收敛且缺少裁决的记录会交给 Brain 补结论。

### 5.3 自动唤醒 Brain（Codex）维护的 6 条触发条件
`prompt_compiler.py` 与 `lifecycle_manager.py` 每次运行都会计算 `brain_trigger_flags`，命中**任意 1 条**即提示启动 `prompts/runtime/brain_next_run.md`：
1. `new_cards_threshold`：自上次 Brain 维护以来，Worker 新建或重读卡片 ≥ **8 份**；
2. `proposed_extensions_waiting`：待 Brain 审批的 `proposed` 延伸分支 ≥ **3 条**；
3. `purge_candidates_waiting`：待 Brain 提纯并审批淘汰的 `distill_pending` 资产 ≥ **3 个**；
4. `p0_ready_for_synthesis`：任一 `P0` 活跃想法本地覆盖率 ≥ **60%** 且尚未填写 `brain_verdict`；
5. `maintenance_overdue`：距上次 Brain 维护超过 **7 天**；
6. `capacity_or_gate_alert`：活跃仓库数达到容量上限 90%（≥ 36/40），或硬门禁连续失败触发熔断。

---

## 6. 定时运行、多 AI 接力与架构师回访闭环

```text
[每日定时 launchd / cron] ──► cycle_orchestrator.py --mode daily-engine (0 Token)
                                ├── 清理运行时缓存/日志膨胀
                                ├── 全库巡检 (种子 + 活跃非种子仓) & 冷门发现
                                ├── 想法匹配 + 缺口搜仓 + 审批分支搜仓 (墓碑 0-Token 拦截)
                                ├── 留存分扫描 (lifecycle_manager --scan)
                                └── 编译最新固定路径提示词 prompts/runtime/*.md
                                           │
                ┌──────────────────────────┴──────────────────────────┐
                ▼ (队列非空 & 熔断关闭)                                ▼ (命中 Brain 触发条件)
  [便宜模型 Worker: DeepSeek Flash]                        [高阶大脑 Brain: Codex]
  固定读取 prompts/runtime/worker_next_run.md              固定读取 prompts/runtime/brain_next_run.md
  • 深读 Top 5 仓 & 建卡                                   • 抽检卡片质量 & P0/P1 方案收口
  • 写回新发现 & proposed 延伸分支                         • 审批/关闭延伸分支 & 优化检索词
  • 跑 cycle_orchestrator.py --mode post-worker            • 提纯 V1~V5 知识进 db/insights/
    └─► 自动过门禁 + 刷新下轮 worker_next_run.md           • 写 db/tombstones.json & 批准删除
                                                           • 跑 cycle_orchestrator.py --mode post-brain
                                                             └─► 物理删除旧卡 + 刷新下轮提示词
                                           │
                                           ▼ (每 2 周或累计 20 仓)
                             [规则架构师 Architect: 回访巡检]
                             读取 prompts/runtime/architect_audit_packet.md
                             • 审视信噪比、提纯率、删除率、提示词漂移、规则盲区
                             • 升级 scoring_model / lifecycle_policy / skills / scripts (v2.x)
```

---

## 7. 公私双轨硬隔离更新表（v2.0）

| 文件 / 目录 | 公私属性 | 说明 |
| :--- | :--- | :--- |
| `docs/autonomous_governance_v2.md`、`db/lifecycle_policy.json`、`db/tombstones.json`、`db/insights/*.md`、`skills/06~07`、`prompts/templates/*`、`scripts/*`、`ops/launchd/*.template` | **Public（可开源）** | 通用方法论、自动化引擎、提纯后的开源架构模式库与反模式库（开源涨 Star 核心资产） |
| `private/decisions_ledger.md`、`private/user_context.md`、`db/ideas/ideas_index.json`、`db/ideas/20*.md`、`prompts/runtime/*`、`memory/research_frontier.json`、`memory/lifecycle_report.json`、`memory/run_log_rollup.json`、`memory/.radar.lock`、`dashboard/private_data.js` | **Private（已写入 `.gitignore` 永不开源）** | 含个人业务主线、私有想法、编译进提示词的私有任务和本机运行状态 |
