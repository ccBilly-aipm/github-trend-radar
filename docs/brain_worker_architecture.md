# 三层协同架构：高阶大脑（Codex）↔ 确定性引擎（Scripts）↔ 便宜执行层（Flash）

> 本文档定义 `github-trend-radar` 的完整「大脑-引擎-执行」分工协议，让**最了解你的高阶 AI（Codex）**专注做需求填充、想法拆解与最终方案决策，让**零成本 Python 脚本**做匹配、初筛、算分与派单，让**便宜模型（DeepSeek v4.1 Flash / 闲置免费 API）**承接大量耗 Token 的深读与建卡工作。

---

## 1. 为什么必须拆成三层？

| 层级 | 担当角色 | 最擅长什么 | 绝对不该让它干什么 | Token 成本 |
| :--- | :--- | :--- | :--- | :--- |
| **Layer 1：高阶大脑（Brain）** | **Codex**（了解你近期工作、痛点、思路）或 Pro 级强模型 | ① 把你模糊的想法、近期在做的事拆解为结构化「想法锚点」与能力模块；② 定义边界与非目标；③ 审校执行层产出并综合成 FDE 可落地方案；④ 迭代评分规则与标签词典 | 遍历几十个 GitHub 仓库读 README / Issues、批量写基础摘要卡 | 高价值、低频次 |
| **Layer 2：确定性引擎（Engine）** | 本地 Python 脚本（`idea_radar.py` / `patrol_gatekeeper.py` / `harvest_builders.py`） | ① 0 Token 本地匹配（想法 × 项目库 × 人物图谱）；② 识别能力缺口并调用 GitHub Search API 找候选仓；③ 防刷榜算分与跨大版本重读闸门；④ 统一生成派单队列；⑤ 硬门禁校验与看板构建 | 主观需求判断、架构取舍与业务方案设计 | **0 Token** |
| **Layer 3：执行工蜂（Worker）** | DeepSeek v4.1 Flash / 闲置免费 API（挂在任意本地壳上） | ① 消费 `memory/worker_missions.json` 派单队列；② 按 5 维度反向拆解仓库需求与可复用架构；③ 深挖低 Star 冷门潜力仓源码；④ 严格过硬门禁落盘 | 自行修改权重规则、臆测你的真实业务目标、跨仓混读 | 极低、高吞吐 |

---

## 2. 端到端数据流（双向闭环）

```text
[你 + Codex（日常对话 / 近期项目 / 碎片灵感）]
        │
        │  使用 prompts/brain_01_codex_intake_and_decompose.md
        ▼
┌──────────────────────────────────────────────────────────┐
│ 私有需求层（.gitignore 严格保护，永不开源）                │
│  • private/user_context.md       （近期主线与能力画像）    │
│  • db/ideas/ideas_index.json     （结构化想法与模块索引）  │
│  • db/ideas/YYYYMMDD_<slug>.md   （单想法详情与复用表）    │
└──────────────────────────┬───────────────────────────────┘
                           │
                           ▼  python3 scripts/idea_radar.py --validate-ideas --match --search-gaps --build-missions
┌──────────────────────────────────────────────────────────┐
│ 确定性引擎层（0 Token）                                    │
│  1. 本地匹配：db/ideas × db/repos_index → 覆盖率 & 缺口    │
│  2. 增量扩搜：对未覆盖能力模块调 GitHub Search API 找候选  │
│  3. 统一派单：合并 P0 想法缺口 + P1 种子巡检 + P2 冷门深挖 │
│     → 输出 memory/idea_matches.json + worker_missions.json│
│  4. 看板刷新：公共写 dashboard/data.js，私有写 private_data│
└──────────────────────────┬───────────────────────────────┘
                           │
                           ▼  使用 prompts/worker_01_execute_mission_queue.md（交给 Flash）
┌──────────────────────────────────────────────────────────┐
│ 便宜执行层（Flash / 闲置免费 API）                         │
│  • 按单批预算（如 5 仓）消费 memory/worker_missions.json   │
│  • 产出 db/repos/<owner>__<repo>.md + 更新 repos_index    │
│  • 必须通过 --sync-signals --validate --strict 硬门禁      │
└──────────────────────────┬───────────────────────────────┘
                           │
                           ▼  重跑 idea_radar.py --match + 刷新看板
[回到 Codex：使用 prompts/brain_02_codex_review_and_synthesize.md]
  • 读 memory/idea_matches.json 与命中仓的 db/repos/*.md
  • 输出 FDE 级组合方案、二次改造点、淘汰项与下一轮深挖指令
  • 将结论写回 db/ideas/ideas_index.json 的 brain_verdict 与想法卡
```

---

## 3. 派单优先级规则（Worker Mission Queue）

`scripts/idea_radar.py --build-missions` 将系统内所有待处理仓库汇总为单一可执行队列 `memory/worker_missions.json`，按以下优先级排序，确保便宜模型的每一分算力都优先服务你的真实需求：

1. **`P0_idea_gap`（最高优先级）**：为你的 `P0` / `P1` 想法中尚未覆盖的能力模块搜索到的高信噪比 GitHub 候选仓。
2. **`P1_seed_patrol`（次优先级）**：`memory/pending_tasks.json` 中尚未入库或触发重读闸门的标杆种子仓（优先 `daily_must_read` 与 S 级仓）。
3. **`P2_hidden_gem`（闲置额度池）**：`memory/discovered_candidates.json` 中的大牛新开仓 / 多人共同 Star 仓，以及 `hidden_gem_queue` 低 Star 潜力仓。

---

## 4. 公私双轨绝对隔离契约

为了保证未来可以放心将本仓库开源到 GitHub 涨 Star，同时又能在本地让 Codex 深度写入你的真实工作上下文与个人点子，系统采用**文件级硬隔离**：

| 维度 | Public 公开层（可推送 GitHub） | Private 私有层（已写 `.gitignore`，永不推送） |
| :--- | :--- | :--- |
| 规则与方法论 | `AGENTS.md`、`docs/`、`skills/`、`prompts/`、`db/scoring_model.json`、`db/taxonomy.json`、`db/seeds.json`、`db/ideas/_template.md`、`db/ideas/_schema.json` | `private/user_context.md`、`private/session_handoff_*.md` |
| 需求与想法 | 无 | `db/ideas/ideas_index.json`、`db/ideas/20*.md` |
| 项目与人物情报 | `db/repos_index.json`、`db/repos/*.md`、`db/builders_index.json`、`llms.txt`、`public_trends.json` | `memory/idea_matches.json`、`memory/worker_missions.json`、`memory/pending_tasks.json`、`memory/discovered_candidates.json`、`memory/etag_cache.json` |
| 本地可视化看板 | `dashboard/index.html`、`dashboard/data.js` | `dashboard/private_data.js`（仅本地加载，开源站无此文件时自动降级为纯公开看板） |

---

## 5. 每周推荐协同节奏（极低人工成本）

- **每周一次 / 有新点子时（5 分钟，用 Codex）**：发 `prompts/brain_01_codex_intake_and_decompose.md`，让 Codex 把你这周新冒出的需求、正在推进的项目痛点更新进 `db/ideas/`。
- **随时 / 每日定时（全自动，0 Token 脚本）**：运行巡检与匹配派单：
  ```bash
  python3 scripts/patrol_gatekeeper.py --patrol
  python3 scripts/idea_radar.py --validate-ideas --match --search-gaps --build-missions
  python3 scripts/patrol_gatekeeper.py --sync-signals --validate --strict --build-dashboard
  ```
- **闲置额度时（用便宜模型 Flash）**：发 `prompts/worker_01_execute_mission_queue.md`，一次清 5 个队列任务并过硬门禁。
- **需要出方案 / 每周五复盘时（5 分钟，用 Codex）**：发 `prompts/brain_02_codex_review_and_synthesize.md`，让 Codex 基于最新匹配结果给你产出直接可用的技术选型与行动清单。
