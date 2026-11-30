# AGENTS.md — GitHub Trend Radar 个人情报与需求反向拆解系统（v2.0 自治治理版）

> **四层协同角色入口（详见 `docs/autonomous_governance_v2.md`）**：
> - **Layer 0 · 规则架构师（Architect / 定期回访强模型）**：制定/迭代规则、门禁、脚本与价值标准，审读 `prompts/runtime/architect_audit_packet.md`
> - **Layer 1 · 常驻维护大脑（Brain / Codex）**：拆解私有需求、审校质量、审批研究延伸、执行「提纯→立碑→批准删除」
> - **Layer 2 · 确定性引擎与调度器（Engine / Python + `launchd`）**：0-Token 全库巡检、匹配、墓碑过滤、算分、缓存瘦身、并发锁、动态提示词编译
> - **Layer 3 · 持续执行工蜂（Worker / DeepSeek v4.1 Flash / 闲置免费 API）**：按固定动态提示词 `prompts/runtime/worker_next_run.md` 批量深读建卡并回传增量发现

## 1. 核心铁律（所有 Agent 必守）

1. **个人能力底座（不绑定单一公司）**：本仓库服务于个人在 AI 时代持续积累 FDE 级技术敏感度与可迁移方案库，不绑定单一雇主或短期业务。
2. **严格遵守写所有权边界（防并发冲突）**：
   - **Worker（便宜模型）只允许写**：`db/repos/*.md`、`db/repos_index.json`（仅当前批次任务仓）、`memory/research_frontier.json`（仅追加 `recently_researched`、`key_discoveries`、`status="proposed"` 延伸分支）、`memory/run_log.jsonl`。**严禁**修改 `db/ideas/`、`db/insights/`、`db/tombstones.json`、`db/scoring_model.json`、`db/taxonomy.json`、`db/lifecycle_policy.json`！
   - **Brain（Codex）负责写**：`private/user_context.md`、`private/decisions_ledger.md`、`db/ideas/`、`db/insights/`、`db/tombstones.json`、`memory/research_frontier.json`（审批/关闭分支）、`db/repos_index.json`（标记 `force_deep_read` / `lifecycle_state="purge_approved"`）。
   - **Engine（Python 脚本）独占派生**：`prompts/runtime/*.md`、`memory/worker_missions.json`、`memory/idea_matches.json`、`memory/lifecycle_report.json`、`dashboard/*.js`、`memory/etag_cache.json`。
3. **本机防膨胀与「先提纯、后立碑、再删除」铁律**：
   - 不允许旧的低价值仓库、归档仓、大体积缓存和流水日志在本机无限堆积（上限全部定义在 `db/lifecycle_policy.json`）。
   - 淘汰任何旧仓库卡前，Brain 必须先按 V1～V5 金标准将可迁移精华提纯到 `db/insights/`（公开通用知识）或 `private/decisions_ledger.md`（私有选型），写入 `db/tombstones.json`（防复读墓碑），再由 `lifecycle_manager.py --apply-approved` 将旧卡移入 macOS 废纸篓并移除索引。
4. **省 Token 与防发散铁律**：
   - 已入库仓先走四选一重读闸门；已立碑仓在冷却期内 0-Token 源头拦截；
   - 研究延伸深度硬上限 `max_depth = 2`，单分支预算 ≤ 3 仓，命中收敛条件即停；
   - 单批 Worker 上限 5 仓、每日累计上限 15 仓，触发连续 2 次门禁失败自动熔断。
5. **跨 Agent 提示词交付铁律**（详见 `private/user_preferences.md`）：凡需交给其他 Agent 执行的任务，先落盘完整提示词（或编译更新 `prompts/runtime/*.md`），并在对话中直接给出可一键复制的 `txt` 短触发词。

## 2. 目录结构地图（v2.0）

```text
github-trend-radar/
├── AGENTS.md / CLAUDE.md               # 所有 Agent 启动必读入口
├── .gitignore                          # 公私双轨硬隔离（private/、db/ideas 数据、prompts/runtime/、memory 运行态永不开源）
├── docs/
│   ├── autonomous_governance_v2.md     # [核心] v2.0 四层治理、价值提纯、淘汰防复读与动态提示词规范
│   ├── brain_worker_architecture.md    # Brain ↔ Engine ↔ Worker 数据流总览
│   ├── architecture_and_rules.md       # 防刷榜评分公式、人物图谱与重读闸门
│   └── roadmap.md                      # 全项目演进路线图与缺口清单
├── db/
│   ├── scoring_model.json              # 防刷榜评分与重读闸门数值配置（v1.1.0）
│   ├── lifecycle_policy.json           # [v2.0] 容量上限、留存分、淘汰、延伸与熔断数值配置（v2.0.0）
│   ├── taxonomy.json                   # 28 个受控能力标签词典
│   ├── seeds.json                      # 标杆种子仓与 S 级人物种子
│   ├── repos_index.json / repos/       # 活跃仓库索引与 Markdown 摘要卡（受 40 份容量上限约束）
│   ├── builders_index.json             # 核心人物权重库（受 120 人上限与 B 级剪枝约束）
│   ├── tombstones.json                 # [v2.0] 已淘汰仓库永久防复读墓碑账本（~200B/条）
│   ├── insights/                       # [v2.0 Public] 提纯后的高密度可迁移知识库
│   │   ├── README.md                   # V1~V5 价值判定与合并规范
│   │   ├── patterns.md                 # V1 可复用架构原语库（PAT-xxx）
│   │   ├── anti_patterns.md            # V2 真实高频痛点与反模式库（ANTI-xxx）
│   │   └── trend_shifts.md             # V4 跨仓范式拐点时间线（SHIFT-xxx）
│   └── ideas/                          # 私有需求锚点层（仅 _template.md 与 _schema.json 公开）
├── private/                            # [Private] 用户上下文、协作偏好、私有决策账本（decisions_ledger.md）
├── scripts/
│   ├── cycle_orchestrator.py           # [v2.0 总控] 文件锁 + 熔断 + daily-engine / post-worker / post-brain / audit-snapshot
│   ├── lifecycle_scan.py               # 独立留存评估，只生成生命周期报告
│   ├── lifecycle_manager.py            # 兼容扫描入口、运行态瘦身、日志滚动压缩、审批后的资产淘汰
│   ├── prompt_compiler.py              # [v2.0 演化] 研究前沿状态机维护 + 动态编译 prompts/runtime/*.md
│   ├── patrol_gatekeeper.py            # 全库巡检（种子+活跃仓）、算分、重读闸门、信号同步、硬门禁、看板构建
│   ├── idea_radar.py                   # 想法校验、0-Token 匹配、墓碑过滤缺口/分支搜仓、统一派单、全景状态
│   ├── harvest_builders.py             # 以仓找人 & 以人找冷门仓（含墓碑拦截）
│   ├── github_api.py                   # 统一鉴权、原子写工具、受控轻量化 ETag 缓存
│   └── export_public_repo.py           # 导出面向外部 AI Agent 的 llms.txt & public_trends.json
├── prompts/
│   ├── templates/                      # [Public] 动态提示词长期模板（Worker / Brain / Architect）
│   ├── runtime/                        # [Private/Auto] 固定路径活提示词（由 prompt_compiler.py 自动覆写）
│   │   ├── worker_next_run.md          # 定时任务 / 便宜模型固定入口
│   │   ├── brain_next_run.md           # Codex 常驻维护与提纯淘汰固定入口
│   │   └── architect_audit_packet.md   # 规则架构师定期回访体检报告包
│   └── brain_*.md / worker_*.md        # 专项引导提示词
├── skills/                             # 7 个标准化 SOP（01~05 基础链路 + 06 大脑常驻维护与提纯淘汰 + 07 架构师巡检）
├── ops/launchd/                        # [v2.0] macOS 定时巡检 plist 模板与自动唤起配置说明
├── memory/                             # 运行时状态（run_log.jsonl 公开；其余缓存/队列/研究前沿/锁均私有）
└── dashboard/                          # 纯静态本地可视化面板（data.js 公开 / private_data.js 私有）
```

## 3. 各角色标准启动流（极简入口）

- **每日定时 / 0-Token 引擎刷新**：
  ```bash
  python3 scripts/cycle_orchestrator.py --mode daily-engine
  ```
- **便宜执行层（Worker / DeepSeek Flash）**：
  - 直接阅读并执行固定入口 **`prompts/runtime/worker_next_run.md`**；
  - 完成后统一执行收尾（过门禁 + 刷匹配 + 自动更新下轮提示词）：
    ```bash
    python3 scripts/cycle_orchestrator.py --mode post-worker
    ```
- **常驻维护大脑（Brain / Codex）**：
  - 首次/新增大块想法用 `skills/01_idea_decomposer.md`；
  - 日常维护、审校、审批延伸、提纯与淘汰统一阅读 **`prompts/runtime/brain_next_run.md`** 并按 `skills/06_brain_maintenance_and_gc.md` 执行；
  - 完成后统一执行收尾（执行批准删除 + 缓存瘦身 + 过门禁 + 刷新下轮 Worker 提示词）：
    ```bash
    python3 scripts/cycle_orchestrator.py --mode post-brain
    ```
- **规则架构师定期回访（Architect）**：
  - 运行 `python3 scripts/cycle_orchestrator.py --mode audit-snapshot`，读取 **`prompts/runtime/architect_audit_packet.md`** 并按 `skills/07_architect_system_audit.md` 巡检迭代规则。
