# openclaw/openclaw

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/openclaw/openclaw |
| 读取时间 | 2026-11-28 |
| 当前版本 / Commit | 最新稳定 Release `v2026.11.10`；最新预发布 `v2026.12.1-beta.1`（2026-11-28）；HEAD `f75bd91` |
| Stars / Forks | 395,357 / 83,017 |
| 仓库形态 | `code_runtime`（`calver_tags`） |
| RepoScore | **98.1**（code 100 · builder 60.0 · demand 100 · momentum 90.4 · penalty 0；v1.1.0 校准：统一按 `steipete` 3.0x → 60.0 计分） |
| 标准化标签 | `personal-agent` · `agent-skills` · `agent-sandbox` |
| 数据口径 | Star/Fork/Open Issues 取 GitHub API；issues 新增、技术 Fork、Star 增速取 OpenDigger 2026-10 月度快照；贡献者取近 30 天 100 条 commit 样本（15 位人类作者）；代码占比取 git tree 快照（truncated，比例仅作参考）；builder 分来自 `steipete`（S 级 3.0x → 60.0）。 |

## 1. 一句话定位

跑在自己设备上的开源个人助理：一个常驻 Gateway 把 WhatsApp、Telegram、Slack、Discord、Signal、iMessage、WebChat 等 20+ 渠道，以及 camera/screen/location/canvas 等设备节点，统一成「你的助理」；状态、记忆与凭据留在本地。

## 2. 反向需求拆解

- 395k stars、83k forks、2026Q1 单季新增约 9.9 万 stars——需求核心是「**在已有的聊天入口里用 AI，并且数据/凭据不离开自己的设备**」。
- 高频 issue 暴露的是「常驻助理」的运维级痛点：
  - **多模型接入可靠性**：DeepSeek v4 Flash 静默回复失败（#116277，196 评论），关闭后仍复发（#121058，97 评论）。
  - **长期运行的存储治理**：Agent SQLite WAL 几天涨到 1.4–2.8GB，阻塞 Gateway 启动（#143524，139 评论）。
  - **插件隔离**：Gateway 在抓取大型外部插件时阻塞数分钟（#160959，87 评论）。
  - **身份与信任**：原生 Agent Identity & Trust Verification RFC（#49971，128 评论）。
  - **渠道与平台**：i18n（#3460，120 评论）、Linux/Windows App（#75，116 评论）、DingTalk 渠道（#26534，78 评论）、飞书插件切换（#8650，69 评论）。
- 真实需求：24/7 可靠（更新不断服、WAL 不爆、插件不阻塞）、渠道覆盖（含中国 IM）、模型可替换、安全默认可控、多端一致。

## 3. 关键架构 / 可复用做法

- **单宿主单 Gateway**：唯一打开 WhatsApp 会话的进程；维护 provider 连接，暴露 typed WebSocket API，首帧必须 `connect`，请求/响应帧按 JSON Schema 校验；事件含 `agent`、`chat`、`presence`、`health`、`heartbeat`、`cron`。
- **控制面与设备节点分离**：macOS App / CLI / Web UI / TUI 作为控制端，一条 WS 连接；节点以 `role: node` 接入并声明 caps（`camera.*`、`screen.record`、`location.get`、`canvas.*`），设备级配对与审批。
- **一切皆插件**：渠道、模型 Provider、工具、技能、插件都可替换；Core 保持精简，技能/插件市场由 ClawHub 承接。
- **安全模型**：可信 Gateway vs 不可信执行；陌生 DM 默认配对（`openclaw pairing approve`）；沙箱可选；共享 Gateway 只服务互信成员（multiplayer claw）；暴露公网前有 runbook。
- **可运营的更新**：prepared releases + resident launcher，包更新准备时不停止正在服务的 Gateway（2026.12.1-beta.1 highlight）；`openclaw doctor --fix` 做配置迁移与修复。
- **可复用做法**：用本地控制平面统一多渠道/多设备；WS 首帧握手 + Schema 校验；更新流程改成「准备 / 切换」两阶段；身份与信任做成设备级配对。

## 4. 趋势信号判定

Personal Agent 正从「聊天机器人」变成「常驻本地基础设施」：多渠道 inbox、设备能力节点、插件市场、身份与信任、可运营的更新与存储。OpenClaw 代表了「个人 AI 的 self-hosted 操作系统」路线。标签：`personal-agent`、`agent-skills`、`agent-sandbox`。

## 5. 局限与适用边界

- 插件 × 模型 × 平台组合爆炸，回归面极广：DeepSeek 静默失败、Kimi k2p5 事件顺序错误、Antigravity 版本失效等，均是多供应商兼容成本。
- Gateway 单点 + SQLite 状态：长期运行存在 WAL 膨胀与启动阻塞风险（#143524），重度使用需要运维意识。
- 安全默认较强，但沙箱默认可选、工具默认在宿主执行；接入不可信用户必须分 Gateway/容器隔离。
- 中国 IM 渠道（飞书、DingTalk）仍主要依赖社区插件，官方内置支持滞后。
- 仓库体量巨大（约 6.5 万文件、18GB、tree 已 truncated），贡献门槛与 CI 成本高；近 30 天贡献高度集中于少数作者。
