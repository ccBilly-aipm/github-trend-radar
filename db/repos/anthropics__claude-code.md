# anthropics/claude-code

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/anthropics/claude-code |
| 读取时间 | 2026-11-28 |
| 当前版本 / Commit | 最新 Release `v2.1.332`（2026-11-25）；HEAD `102fafb` |
| Stars / Forks | 157,330 / 25,104 |
| 仓库形态 | `release_hub`（`closed_source_core`, `bot_heavy_commits`） |
| RepoScore | **89.1**（code 63.7 · builder 50.0 · demand 100 · momentum 100 · penalty 0；v1.1.0 校准：含 `anthropics` S 级官方组织保底权重 2.5x） |
| 标准化标签 | `coding-agent` · `cli-workflow` · `agent-skills` · `mcp-server` |
| 数据口径 | Star/Fork/Open Issues 取 GitHub API；issues 新增、技术 Fork、Star 增速取 OpenDigger 2026-10 月度快照；活跃贡献者取近 30 天 100 条 commit 样本（其中 98 条为 actions-user 发布自动化）；代码占比取 git tree 快照。 |

## 1. 一句话定位

Anthropic 终端 Coding Agent 的发行、插件与反馈枢纽：用 hooks、skills、MCP 与遥测，把编码代理做成可治理、可观测、可跨端接续的工作流。产品本体闭源，仓库更多承担 Release Notes、插件/示例、配置与 Issue Tracker 的角色。

## 2. 反向需求拆解

- **成本与额度可预测性**是第一痛点：#16157「Max 订阅瞬间触发用量上限」有 1,501 条评论；#38335「3 月 23 日后 Max 会话额度异常快速耗尽」879 条；#13568 用量掉得过快 325 条。用户要的不是更强模型，而是可解释、可预算的消耗。
- **配置与订阅的可移植性**：#6235 支持 AGENTS.md（410 评论，已关闭）、#17118 支持 OpenCode 与 Max 计划（410 评论，已关闭）——用户反对被单一工具锁定，希望 agent 配置跨工具复用。
- **长时间运行的稳定性**：终端滚动/闪烁（#826 354 条、#769 307 条）、多 Connector 账号（#27302 328 条）、Buddy 回归（#45596）——会话越长，UI 卡顿、状态丢失、个性化缺失越致命。
- 最新 Changelog 的修复方向也印证需求：auto-compaction 多次失败后仍尝试最后一次、summary 超长截断后重试、hook 卡死/输出洪泛、MCP server 刷屏、SSE 断线重连、插件缓存目录膨胀——维护团队在补「长跑可靠性与隔离性」。
- 真实需求总结：成本可控、配置可移植、长会话不崩、扩展互不拖垮、终端/IDE/桌面/云端体验一致。

## 3. 关键架构 / 可复用做法

- **多端同一代理**：terminal → VS Code / Desktop Code tab → Agent SDK / Remote Control；会话可以迁移与恢复（worktree、remote control、云端会话）。
- **三层扩展治理**：权限规则（permission rules）+ hooks（`PreToolUse`、新增 `PreSkillShellCommand` 可拒绝技能/命令内联 shell）+ skills（含 MCP server 暴露的 `server:skill` 命名空间，beta）。
- **上下文治理**：auto-compaction、CLAUDE.md/rules 去重、@-mention 大文件先告知尺寸、compaction 失败降级；这些是「长任务 Agent」的通用必答题。
- **观测与分发**：OpenTelemetry `assistant_response` 事件、`/stats`、debug logging；插件市场（`.claude-plugin`）与原生安装（install.sh / brew / winget，npm 已标记废弃）。
- **可复用做法**：把每类扩展（tool/skill/MCP/hook）做成可独立禁用与隔离的单元；对 hook/MCP 输出做限流；长任务设置超时、降级与可恢复点；把 token/成本暴露在 UI。

## 4. 趋势信号判定

Coding Agent 正从「一次性补全」转向「可治理的常驻执行环境」：hooks 权限、上下文压缩、MCP 生态、多端会话接续、成本遥测。Claude Code 的 issue 结构说明，竞争焦点已从模型能力转移到运行时的可靠性与治理。标签：`coding-agent`、`cli-workflow`、`agent-skills`、`mcp-server`。

## 5. 局限与适用边界

- 仓库不是完整开源产品：产品本体闭源，仓库主要是发布、插件与反馈入口；不能把仓库代码占比 97% 误读为产品源码开放。
- Issue 总量约 10.9 万（含关闭），去重与响应压力极大，社区反馈容易被淹没。
- 额度、模型路由与服务端行为不可自托管；企业/受限云环境依赖 Bedrock、Google Cloud、Foundry 等适配，Changelog 中相关兼容修复占比很高。
- 扩展生态带来 token 与安全边界问题（技能一次注入 156k tokens、MCP server 刷屏、hook 卡死），需要平台侧隔离与配额。
- v1.1.0 评分校准说明：已通过 `org_tier_floors` 给官方组织仓补充 2.5x（50 分）保底背书，总分修正为 75.9；后续运行 `harvest_builders.py` 扩充维护者后将由真实人物权重和自然接管。
