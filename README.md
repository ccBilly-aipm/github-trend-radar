# GitHub Trend Radar

> **An AI-Agent-Readable GitHub Trend Radar & Four-Layer Autonomous Open-Source Intelligence Engine.**  
> 面向 AI 时代工程师与 AI Agent 的**防刷榜 GitHub 趋势雷达、高权重人物图谱与四层自治知识提纯系统**。

[![CI Validate](https://github.com/ccBilly-aipm/github-trend-radar/actions/workflows/ci-validate.yml/badge.svg)](https://github.com/ccBilly-aipm/github-trend-radar/actions/workflows/ci-validate.yml)
[![Daily Public Refresh](https://github.com/ccBilly-aipm/github-trend-radar/actions/workflows/daily-public-refresh.yml/badge.svg)](https://github.com/ccBilly-aipm/github-trend-radar/actions/workflows/daily-public-refresh.yml)
[![Python 3.9+ Stdlib Only](https://img.shields.io/badge/python-3.9%2B%20stdlib%20only-3776AB)](https://www.python.org/)
[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)

**Live Dashboard (GitHub Pages)**：[https://ccBilly-aipm.github.io/github-trend-radar/](https://ccBilly-aipm.github.io/github-trend-radar/)  
**For AI Agents (Zero-Scrape Entrypoints)**：[`llms.txt`](llms.txt) · [`public_trends.json`](public_trends.json) · [`db/insights/`](db/insights/README.md) · [`db/tombstones.json`](db/tombstones.json)

---

## English TL;DR

**GitHub Trend Radar** is a **zero-dependency, folder-driven, tool-agnostic** open-source intelligence engine built with pure Python 3.9+ stdlib and a static HTML/JS dashboard. It solves four recurring problems in tracking the AI open-source ecosystem:

1. **Star-farming noise**: Scores repositories by real non-bot code activity (25%), weighted builder endorsement (30%), real demand density via issues/PRs/technical forks (25%), and 14-day smoothed star momentum (20%), with explicit penalties for `awesome-` lists and high-star/low-activity shells.
2. **Token waste on stale repos**: A deterministic 4-condition **Re-Read Gatekeeper** skips unchanged repositories at 0 LLM tokens, and a lightweight **Tombstone Ledger** (`db/tombstones.json`) blocks rejected/archived repos at the source.
3. **Lagging trending lists**: Tracks a weighted **Builder Graph** (S / A / B tiers combined with [OpenDigger](https://open-digger.cn/) OpenRank) to surface emerging capability clusters before repositories go mainstream.
4. **Local bloat & privacy boundaries**: Enforces strict capacity caps with a **Distill → Tombstone → Purge** lifecycle (`db/insights/` keeps reusable engineering patterns, anti-patterns, and paradigm shifts), plus file-level **Public / Private hard isolation** guarded by `scripts/privacy_audit.py`.

---

## 为什么做这个项目？

GitHub Trending 与传统榜单在 AI 开源浪潮中存在四个痛点：
- **刷 Star 与营销噪音严重**：高星低活 Demo、`awesome-` 列表掩盖了真正有工程价值的开源运行时；
- **重复读老仓浪费 Token**：缺乏增量判定机制，每次巡检都重新让大模型通读仓库；
- **榜单滞后于一线核心开发者**：真正的技术拐点往往先体现在高权重 Builder 的新仓与共同关注中；
- **个人真实需求与开源巡检割裂**：缺少把「个人技术痛点」和「低成本自动化巡检」高性价比协同起来的框架。

---

## 核心架构：四层自治协同（v2.0）

所有规则、状态、索引与知识库均以纯文件（JSON + Markdown）形式存在，**工具无关**，可被任意 Agent 壳（Codex、Trae CLI、Claude Code、DeepSeek Harness 等）无缝接管：

```text
Layer 0 · 规则架构师（Architect / 强模型定期回访）
   │ 审读 architect_audit_packet.md，校准评分公式、门禁与生命周期策略
   ▼
Layer 1 · 常驻维护大脑（Brain / Codex 等强模型）
   │ 拆解私有想法锚点 → 审校建卡质量与 FDE 选型收口
   │ 审批研究延伸分支 → 提纯精华入 db/insights/ → 签发墓碑与淘汰批准
   ▼
Layer 2 · 确定性引擎与调度器（Engine / 零依赖 Python + launchd / GitHub Actions，0 LLM Token）
   │ 全库增量巡检 · 防刷榜算分 · 重读闸门 · 0-Token 本地匹配 · 墓碑过滤扩搜
   │ 内核 flock 并发锁 · 原子写 · 熔断器 · 缓存/日志防膨胀 · 自动编译动态提示词
   ▼
Layer 3 · 持续执行工蜂（Worker / 便宜模型或闲置免费 CLI）
     固定读取 prompts/runtime/worker_next_run.md，按批次逐仓深读建卡并过严格硬门禁
```

---

## 核心特性

1. **多维防刷榜评分（Anti-Star-Farming）**
   - `RepoScore = 0.25 × 代码活度 + 0.30 × 人物背书 + 0.25 × 需求密度 + 0.20 × 14 天增速平滑 − 惩罚项`（详见 [`db/scoring_model.json`](db/scoring_model.json)）。
   - 过滤 Bot 提交，识别 `code_runtime` / `spec_and_skills` / `release_hub` 三类仓库防止误杀；OpenDigger 缺失时自动回退 GitHub API，支持 `--recalibrate` 口径一致性重算。
2. **核心人物权重网络（Builder Graph）与趋势簇**
   - 结合 [OpenDigger](https://github.com/X-lab2017/open-digger) 免费静态 OpenRank 与项目维护履历，自动将核心开发者划分为 S（`3.0x`）/ A（`1.5x`）/ B（`0.8x`）三级。
   - 近 30 天内同一标准能力标签（[`db/taxonomy.json`](db/taxonomy.json)）下关联人物权重和 `≥ 6.0` 自动聚类为「新兴趋势簇」。
3. **跨大版本重读闸门（Re-Read Gatekeeper）**
   - 已入库项目仅满足四选一（SemVer 主版本跃迁 / 距上次读取 >14 天且非文档提交 ≥40 且目录树哈希变化 / Star 或 S-A 人物拐点 / 显式 `force_deep_read`）才触发重读，平时 0 LLM Token 跳过。
4. **先提纯、后立碑、再淘汰（Distill → Tombstone → Purge）**
   - 活跃仓库卡硬上限 40 份、人物硬上限 120 人、ETag 缓存硬上限 2 MB、活跃日志硬上限 60 行（[`db/lifecycle_policy.json`](db/lifecycle_policy.json)）。
   - 淘汰前必须先把可迁移工程精华提纯到 [`db/insights/`](db/insights/README.md)（`patterns.md` / `anti_patterns.md` / `trend_shifts.md`），并在 [`db/tombstones.json`](db/tombstones.json) 立碑以永久防复读。
5. **AI-Agent 原生可读 & 纯静态看板 v2**
   - 外部 AI Agent 可直接读取 [`llms.txt`](llms.txt) 和 [`public_trends.json`](public_trends.json)（Schema `v2.0`，含趋势簇、高信号项目、S/A 人物、提纯洞察与避坑墓碑）。
   - [`dashboard/index.html`](dashboard/index.html) 零构建、零外部 CDN，离线双击即可打开；部署至 GitHub Pages 无私有文件时自动优雅降级为纯公开趋势看板。
6. **公私双轨硬隔离与安全审计**
   - 内置 [`scripts/privacy_audit.py`](scripts/privacy_audit.py) 与 Git `pre-commit` 钩子，联合 `.gitignore` 和 GitHub Actions CI，拦截凭据、本机绝对路径、私有引用和自定义敏感词。

---

## AI-Agent-Readable 入口一览

如果你是外部 AI Agent，或希望让你的 Agent 直接消费本仓库的实时情报，推荐按以下顺序读取：

| 入口文件 | 用途 |
| :--- | :--- |
| [`llms.txt`](llms.txt) | 面向 LLM 的极简纯文本全景索引（趋势簇、Top 仓、S/A 人物、提纯洞察、墓碑避坑） |
| [`public_trends.json`](public_trends.json) | 结构化公开趋势汇总 JSON（`github-trend-radar-public/v2.0`） |
| [`db/insights/patterns.md`](db/insights/patterns.md) | V1 可复用架构原语库（`PAT-xxx`） |
| [`db/insights/anti_patterns.md`](db/insights/anti_patterns.md) | V2 真实高频工程反模式库（`ANTI-xxx`） |
| [`db/insights/trend_shifts.md`](db/insights/trend_shifts.md) | V4 跨仓范式拐点时间线（`SHIFT-xxx`） |
| [`db/tombstones.json`](db/tombstones.json) | 已淘汰/归档仓库防复读墓碑与复活条件 |
| [`db/repos_index.json`](db/repos_index.json) | 全量活跃仓库评分拆解与能力标签索引 |

---

## 快速开始

仅需 **Python 3.9+**（零第三方依赖）。联网巡检与扩搜会自动复用本机 `gh` 登录，也支持 `GITHUB_TOKEN` 环境变量或根目录 `.env` 覆盖。

```bash
# 1. 克隆仓库并运行全量回归测试（97+ 离线单元测试）
git clone https://github.com/ccBilly-aipm/github-trend-radar.git
cd github-trend-radar
python3 -m unittest discover -s tests -v

# 2. 一屏查看三层协同全景水位与自治健康度
python3 scripts/idea_radar.py --status

# 3. 执行单入口每日 0-Token 引擎（缓存瘦身 → 全库巡检 → 匹配派单 → 严格门禁 → 编译提示词 → 刷新看板）
python3 scripts/cycle_orchestrator.py --mode daily-engine
# 或仅离线本地刷新（跳过 GitHub 联网请求）
python3 scripts/cycle_orchestrator.py --mode daily-engine --skip-network

# 4. 打开纯静态本地可视化看板 v2
open dashboard/index.html

# 5. 导出面向外部 AI Agent 的 llms.txt 与 public_trends.json
python3 scripts/export_public_repo.py

# 6. 人物权重回填后校准 builder 分与总分（先预览，再写回）
python3 scripts/patrol_gatekeeper.py --recalibrate --dry-run
python3 scripts/patrol_gatekeeper.py --recalibrate

# 7. 以仓找人扩充人物库 & 扫描 S/A 级人物近期动态发现冷门潜力仓
python3 scripts/harvest_builders.py --harvest-builders --discover-gems

# 8. 运行公私边界硬审计（支持安装 .git/hooks/pre-commit 自动拦截）
python3 scripts/privacy_audit.py --check-gitignore --check-git --check-files --strict
python3 scripts/privacy_audit.py --install-hook
```

### 本机定时巡检（macOS `launchd`）与多 CLI Worker 适配

```bash
# 预览并校验 plist（不修改 ~/Library/LaunchAgents）
bash ops/launchd/manage_launchd.sh dry-run

# 安装形态 A（每日 09:15 纯 0-Token 引擎刷新）
bash ops/launchd/manage_launchd.sh install --hour 9 --minute 15
bash ops/launchd/manage_launchd.sh status

# 预览多 CLI Worker 自动唤起适配器（支持 traecli / codex / claude / generic）
python3 scripts/worker_runner.py --adapter traecli --dry-run
```

更多配置与形态 B 自动唤起说明见 [`ops/launchd/README.md`](ops/launchd/README.md)。

---

## 目录结构与公私双轨硬隔离

| 维度 | Public 公开层（提交到 GitHub） | Private 私有层（`.gitignore` 硬隔离，永不提交） |
| :--- | :--- | :--- |
| **宪法、规则与方法论** | `AGENTS.md`、`docs/`、`skills/`、`prompts/templates/`、`db/scoring_model.json`、`db/lifecycle_policy.json`、`db/taxonomy.json`、`db/seeds.json` | `private/`（个人上下文、协作偏好、V3 私有选型决策账本 `decisions_ledger.md`、可选敏感词表 `privacy_blocklist.txt`） |
| **需求锚点与动态提示词** | `db/ideas/_template.md`、`db/ideas/_schema.json` | `db/ideas/ideas_index.json`、`db/ideas/20*.md`、`prompts/runtime/`、`prompts/dev/` |
| **情报索引与提纯知识** | `db/repos_index.json`、`db/repos/*.md`、`db/builders_index.json`、`db/insights/*.md`、`db/tombstones.json`、`llms.txt`、`public_trends.json`、`memory/run_log.jsonl` | `memory/etag_cache.json`、`memory/pending_tasks.json`、`memory/discovered_candidates.json`、`memory/idea_matches.json`、`memory/worker_missions.json`、`memory/research_frontier.json`、`memory/lifecycle_report.json`、`memory/.radar.lock` |
| **可视化面板与运维** | `dashboard/index.html`、`dashboard/data.js`、`ops/launchd/*.template`、`ops/launchd/manage_launchd.sh`、`.github/workflows/` | `dashboard/private_data.js`、`ops/launchd/*.local.plist`、`ops/launchd/logs/`、`.env` |

---

## 自动化工作流（GitHub Actions & Pages）

仓库内置两条开箱即用的零依赖工作流：
- **[`ci-validate.yml`](.github/workflows/ci-validate.yml)**：每次 Push / PR 自动运行全部 `unittest`、数据库严格门禁 `--validate --strict` 与 `privacy_audit.py` 公私边界审计。
- **[`daily-public-refresh.yml`](.github/workflows/daily-public-refresh.yml)**：每日定时在纯公开模式下执行增量巡检、重新打包 `dashboard/data.js` 与 `llms.txt` / `public_trends.json`；当仓库变量 `ENABLE_GITHUB_PAGES=true` 时自动将公开静态看板部署至 GitHub Pages（白名单打包，显式排除任何私有文件）。

---

## 延伸阅读

- [四层自治演化与价值提纯规范（v2.0）](docs/autonomous_governance_v2.md)
- [防刷榜评分公式、人物图谱与重读闸门](docs/architecture_and_rules.md)
- [Brain ↔ Engine ↔ Worker 三层协同数据流](docs/brain_worker_architecture.md)
- [演进路线图（Roadmap）](docs/roadmap.md)

## License

[MITNC-1.0（MIT + NO CLAUDE）](LICENSE)
