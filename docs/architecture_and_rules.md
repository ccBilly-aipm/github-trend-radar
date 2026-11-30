# GitHub Trend Radar — 系统架构、规则与防踩坑总览

## 1. 核心目标

构建一套**工具无关、文件夹驱动、带本地可视化面板**的个人 AI 趋势雷达系统：

1. **想法锚点反搜**：将模糊点子拆解为「痛点 / 场景 / 能力模块 / 检索词」，在项目库与 GitHub 中精准索引可复用方案。
2. **双维定期巡检**：同时追踪「标杆仓库」与「高权重核心开发者（Builder Graph）」，把多位大牛的隐性投入聚合成市场趋势画像。
3. **算力分层与冷门深挖**：强模型定策略，Flash 级模型（如 DeepSeek v4.1 Flash）或闲置免费 API 负责执行巡检，并专门深挖尚未爆火的低 Star 潜力仓。

## 2. 多维防刷榜评分模型（RepoScore）

$$\text{RepoScore} = 0.25 \cdot S_{\text{code}} + 0.30 \cdot S_{\text{builder}} + 0.25 \cdot S_{\text{demand}} + 0.20 \cdot S_{\text{momentum}} - P_{\text{penalty}}$$

- **$S_{\text{code}}$（25%）**：近 30 天非 Bot 独立代码贡献者数 + 非文档类 Commit 占比（过滤 `actions-user`、`[bot]` 等自动化账号）。
- **$S_{\text{builder}}$（30%）**：维护者或近 30 天参与/Star 账号中命中的 S/A 级人物权重系数和（`weight_multiplier` 之和），与头部官方组织保底权重（`org_tier_floors`）取 `max`，避免官方仓冷启动失分且不重复叠加。
- **$S_{\text{demand}}$（25%）**：有效功能/架构 Issues + 外部 PR 对数平滑 + 有效二次开发 Fork 比例（参考 [OpenDigger](https://open-digger.cn/en/docs/user-docs/intro) 的 `technical_fork` 指标）；若仓库关闭 Issue Tracker（`issues_disabled`），自动切换 Fork/星标比与 Discussions/PR/技术 Fork 代理计分。
- **$S_{\text{momentum}}$（20%）**：近 14 天 Star 增量对数平滑值（`log2(star_14d + 1) * 6.5`），兼顾低星黑马与热门仓区分度，避免头部全员 100 分。
- **$P_{\text{penalty}}$**：`awesome-` / 纯文档仓（`code_runtime` 代码占比 < 15%）扣 40 分（官方 `spec_and_skills` / `release_hub` 仓豁免低代码误伤，但仍拒绝 `awesome-`）；高星低活异常仓（Star > 1,000 且近 30 天代码贡献者 ≤ 1）扣 35 分。

## 3. 人物权重网络（Builder Graph）

$$\text{BuilderWeight} = 0.40 \cdot W_{\text{track}} + 0.30 \cdot W_{\text{openrank}} + 0.20 \cdot W_{\text{consistency}} + 0.10 \cdot W_{\text{manual}}$$

- **OpenRank 数据源**：直接利用 [OpenDigger](https://github.com/X-lab2017/open-digger) 免费静态 JSON（`https://oss.open-digger.cn/github/{login}/openrank.json`）。
- **分级与趋势簇**：S 级（系数 `3.0`）、A 级（系数 `1.5`）、B 级（系数 `0.8`）。近 30 天内同一能力标签下，去重人物权重和 ≥ `6.0` 自动聚类为「新兴趋势簇」。

## 4. 跨大版本重读闸门（Re-Read Gatekeeper）

已入库项目满足以下 4 条任意一条才派发 Flash 重读，否则仅刷新时间戳与指标（0 LLM Token）：

1. **条件 A（规范大版本）**：Release 主版本号递增（如 `v1.x -> v2.0`）或首次迈入 `v1.0`。
2. **条件 B（无规范 Tag 的实质重构）**：距上次读取 > 14 天，新增 ≥ 40 次非文档 Commit（或含 breaking/rewrite 关键词），且核心代码目录树哈希发生变化。
3. **条件 C（拐点突变）**：Star 翻倍且增量 ≥ 1,000，或新增 ≥ 2 位 S/A 级人物深度参与/Star。
4. **条件 D（按需深读）**：人工标记 `force_deep_read: true`。

## 5. 关键工程踩坑与对策

| 踩坑点 | 工程对策 |
| :--- | :--- |
| GitHub REST API 限流（匿名核心额度 60 次/小时，个人认证通常为 5,000 次/小时） | 复用本机 `gh` 登录，支持指定 `GITHUB_TOKEN`。巡检使用 `ETag` 条件请求，已认证的 304 响应不扣核心额度。遇到限流时结束本批请求，按提示时间重试。见 [REST 限流文档](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api)。 |
| 多壳切换导致 Markdown 格式漂移 | 结构化元数据强制写 JSON 并通过脚本校验，分析正文写 Markdown。 |
| 人物动态噪音大（Fork/dotfiles） | 采集层硬过滤 `ForkEvent`、`dotfiles` 和纯文档 Commit。 |
| 看板维护成本过高 | 采用纯静态单页 HTML（`dashboard/index.html`），零后端、零数据库。 |
