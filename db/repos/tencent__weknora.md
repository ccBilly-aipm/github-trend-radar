# tencent/weknora

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/tencent/weknora |
| 读取时间 | 2026-11-28 |
| 当前版本 / Commit | 最新稳定 `v0.9.1`（2026-11-24）；HEAD `c378635` |
| Stars / Forks | 38,387 / 5,400 |
| 仓库形态 | `code_runtime` |
| RepoScore | **88.3**（code 100 · builder 80 · demand 100 · momentum 71.6 · penalty 0） |
| 标准化标签 | `enterprise-rag` · `document-parsing` · `llm-wiki` · `agent-sandbox` |
| 数据口径 | GitHub REST 完整分页，滚动 30 天（2026-10-29 05:06:33 至 2026-11-28 05:06:33 UTC）。默认分支 659 次提交，按关联账号去重得 **125 位非 Bot 作者**，排除 1 次 Bot 提交及 2 次未关联账号的提交。按最近更新时间和创建者筛选，有效 **1,473 条**（405 个 Issue、1,068 个 PR），共排除 1 条 Bot 记录及 0 条未关联记录。 |

> 2026-11-28 按 v1.1.0 复核，得分 88.3，超过 65 分入库线，状态为 `indexed`。OpenDigger 按官方仓名 `Tencent/WeKnora` 提供月度数据。

- 代码活跃度按每位非 Bot 作者 12 分计算，125 位作者已达到 100 分上限。人物背书取 5 位关联 B 级开发者权重之和 4.0，与腾讯 A 级组织保底 1.5 取较大值，再乘 20，得到 80 分。
- 需求密度按 `8.5 × log2(1473 + 1) + min(30, 150 × 680 / 5400)` 计算，封顶后为 100 分。技术 Fork 取 2026-10 月报，分母为本轮 GitHub Fork 总数。[OpenDigger 技术 Fork](https://oss.open-digger.cn/github/Tencent/WeKnora/technical_fork.json)
- Star 动量依照巡检脚本，用 2026-10 新增的 4,414 个 Star 折算 14 天增量，`round(4414 × 14 / 30) = 2060`，动量得 71.6 分。扣分为 0。[OpenDigger Star 月报](https://oss.open-digger.cn/github/Tencent/WeKnora/stars.json)

## 1. 一句话定位

腾讯开源的 LLM 知识平台：把原始文档转成可问答的 RAG、可多步执行的推理 Agent、以及可自我维护的 Wiki，面向企业文档与 IM 场景做「知识找得到、用得上」。

## 2. 反向需求拆解

- 最高热度 issue 是成本/效率：#1679（77 评论，open）重建/重解析知识时应复用 OCR、Embedding、Wiki Map 等缓存，避免全量重算——**增量索引成本**是知识库第一痛点。
- 产品能力诉求：#1248（51 评论）问答点赞点踩；#1418（44 评论）希望支持 MySQL 作为底层数据库；#1707（42 评论，已关闭）增加钉钉文档数据源；#1311（39 评论，已关闭）多级文件夹；#917（24 评论）PC/平板/安卓适配。
- 近期真实缺陷：#4268（3 评论）上传拒绝合法中日韩文件名（报「文件名包含非法字符」）；#4725（3 评论）引用流式解码器静默删除答案中的字面 `<ref ...>` 文本。
- 合入侧证据（2026-11-27 当天密集合并）：#6055/#6053/#6054 Confluence 转换保留删除线、draw.io 数据、内联任务状态；#6023 批量索引跳过空白 embedding 输入；#6030 空页面逃生口改为「无来源才允许」；#6086 尊重显式零 token 预算。
- 真实需求：企业知识库的**增量重算、解析保真、数据源覆盖（飞书/Confluence/GitLab/钉钉）、检索引用可信、多端可用、多租户与 IM 分发**。

## 3. 关键架构 / 可复用做法

- **一套底座三种产物**：RAG 负责查、Agent 负责多步任务、Wiki 负责组织知识；三者共享同一知识底座（README 明确「All three work…」）。
- **Go monorepo 分层**：`docreader/` 文档解析、`internal/` 核心服务、`migrations/` 数据库迁移、`mcp-server/` MCP 工具面、`cli/`、`models/`、`config/`、`frontend/`、`miniprogram/`、`helm/`、`deploy/`、`dataset/`；支持 Docker Compose 与 Helm。
- **数据源与渠道**：自动同步飞书 Wiki / 飞书 Drive / Confluence / GitLab / 腾讯 IMA 等；问答分发到企业微信、飞书、Slack、Telegram 等 IM；提供嵌入 widget 与 Chrome 扩展。
- **Agent 工具面**：Skills 可从 ClawHub / SkillHub / Git / ZIP 安装，运行在 **session 级持久 Docker 沙箱**；工具箱统一 MCP 服务与 skills；跨会话长期记忆保存用户画像、偏好与事实；v0.9.1 增加沙箱浏览器登录态交接与图片查询/段落检索。
- **可复用做法**：解析→分块→embedding→wiki map 的分级缓存键设计；Confluence 等富文本保真转换；空白 embedding 输入过滤；空文档/零预算的显式语义；多租户 + IM 渠道分发；沙箱化 skills。

## 4. 趋势信号判定

RAG 平台正在演进为「Agentic 知识运营」：不只检索，还要自动整理成 Wiki、用沙箱跑技能、通过 IM 分发，并把增量索引成本压下来。企业知识库的竞争点从「向量检索」转向「解析保真 + 增量成本 + 多源协同」。标签：`enterprise-rag`、`document-parsing`、`llm-wiki`、`agent-sandbox`。

## 5. 局限与适用边界

- **评分窗口**：贡献者与 Issue/PR 覆盖滚动 30 天。Star 动量和技术 Fork 使用最近完整月，月内活动突增或回落会影响折算精度。
- **部署与升级重**：需要关系库、向量检索、对象存储与解析服务；文档中明确升级需执行数据库迁移，生产升级要窗口。
- **多租户与内容安全**：企业场景涉及租户隔离、文档权限、IM 身份映射；1,063 个 open issues 说明边界条件仍多。
- **License 需确认**：GitHub API 返回 NOASSERTION（README badge 标 MIT），商用前读 LICENSE 原文。
- **该用**：中国企业文档生态（飞书/企业微信/钉钉/Confluence）下的自托管知识库；需要 RAG+Agent+Wiki 一体、增量重解析、IM 分发与沙箱技能的团队。
- **别用**：轻量个人笔记；没有运维团队；需要开箱 SaaS 与明确 SLA；只做单一向量检索的极简需求。
