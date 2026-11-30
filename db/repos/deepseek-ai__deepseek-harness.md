# deepseek-ai/deepseek-harness

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/deepseek-ai/deepseek-harness |
| 读取时间 | 2026-11-28 |
| 当前版本 / Commit | 最新预发布 `dsh-v0.2.3-alpha.2`（2026-11-22）；无稳定 Release；HEAD `4b399c3` |
| Stars / Forks | 288,109 / 35,992 |
| 仓库形态 | `code_runtime`（`issues_disabled`, `prerelease_only`） |
| RepoScore | **85.7**（code 100 · builder 50.0 · demand 75.8 · momentum 88.5 · penalty 0；v1.1.0 校准：`deepseek-ai` 组织保底 2.5x + `issues_disabled` 改用 Fork/星标比与代理事件计分） |
| 标准化标签 | `agent-harness` · `tool-calling` · `agent-sandbox` |
| 数据口径 | Star/Fork 取 GitHub API；issues 新增、技术 Fork、Star 增速取 OpenDigger 2026-10 月度快照；该仓 Issue Tracker 关闭，demand 分仅由技术 Fork 比例构成；贡献者取近 30 天 100 条 commit 样本；代码占比取 git tree 快照。 |

## 1. 一句话定位

DeepSeek 的开源 Agent Harness：基于「一切皆插件」的 Cordis 运行时，把模型适配器、工具注册表、会话日志与 Agent Loop 都做成可替换插件，支持 Web、headless、SDK、ACP 与 Electron 桌面。

## 2. 反向需求拆解

- 288k stars、36k forks，2026-09 单月新增约 3 万 stars、2026-10 再增约 2.7 万——开发者要的不是又一个聊天壳，而是一个**不锁定模型、工具、UI 的本地 Agent 底座**。
- 仓库关闭 Issue Tracker，反馈走 GitHub Discussions；这意味着需求信号不在 issue 列表，而在插件生态（`dsh-plugin` topic）与 SDK 集成。对情报系统是一个重要提醒：**issue 数为 0 ≠ 没有需求**。
- 被满足的真实需求：可组合（profile/bundle/patch 分层）、可回滚（插件注册是 effect，卸载自动回滚）、可嵌入（TypeScript/Python SDK、ACP）、可本地与桌面运行（Electron 打包完整 runtime）。
- 从架构文档能反推的核心诉求：团队不想再维护「一个越改越乱的核心」，而是希望任何团队都能在旁边挂插件、按 profile 组装，不用 fork 主仓。

## 3. 关键架构 / 可复用做法

- **Cordis 插件树**：插件向共享 context 提供 service、typed events 与 reversible effects；没有特权核心，扩展 = 在既有插件旁挂新插件，卸载时注册自动回滚。
- **Profile / Bundle / Patch 三层**：`web`、`headless`、`sdk`、`sdk-minimal`、`acp` 五种 profile；bundle 用 `package.json` 的 `dsh` 字段声明；patch 按行 id 替换整段配置或插入新行；HMR 仅 base 开启 config-only。
- **会话与回合模型**：append-only `SessionEvent` 日志；turn = 0..n steps，step = 一次模型请求 + 工具调用；事件分 session（持久）/ agent（实时）/ capability（策略）三层；`agent/pre-step`、`agent/request`、`llm/stream`、`tools/*` 是 waterfall，`agent/turn-stopping` 串行。
- **统一底座**：`dsh-base` 集中 model adapters、tools、persistence、sandbox & approval policy、settings、credentials、telemetry；桌面端 Electron 内置同一套生产 runtime，通过 Node IPC 与 Web 层通信。
- **可复用做法**：用「profile + patch」替代 fork；会话写成 append-only 事件日志，便于回放、压缩与审计；把安全策略挂到 capability events，而不是改 Agent Loop。

## 4. 趋势信号判定

Agent Harness 正在「操作系统化」：插件树、可逆副作用、事件分层、ACP/SDK 嵌入、桌面与 Web 共用 runtime。未来的差异化不在模型调用，而在组合能力与治理边界。标签：`agent-harness`、`tool-calling`、`agent-sandbox`。

## 5. 局限与适用边界

- Developer preview，官方明确会有兼容性破坏性变更；无稳定 Release，生产使用需锁定 commit。
- Issue Tracker 关闭，外部缺陷无法结构化追踪；v1.1.0 已为 `issues_disabled` 仓库启用 Fork/星标比与代理事件计分（demand 修正为 75.8），后续补齐 Discussions/PR 计数后可进一步精确。
- Node 版本要求严格（24.22.3+ / 26.13.1+），旧环境接入成本高。
- `SAFETY.md` 明示未做安全审计，沙箱与审批不能保证隔离；插件可访问网络、进程、凭据与文件，需在 disposable VM/容器中运行。
- 贡献高度集中：近 30 天 100 条 commit 仅 12 位人类作者，OpenDigger 月度参与者约 2 人——生态仍早期，第三方插件质量与兼容性是最大不确定性。
