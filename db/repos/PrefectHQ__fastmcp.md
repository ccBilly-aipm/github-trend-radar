# PrefectHQ/fastmcp

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/PrefectHQ/fastmcp |
| 读取时间 | 2026-11-28 |
| 当前版本 / Commit | 最新稳定 `v4.2.6`（2026-11-25）；预发布 `v4.2.7a1`（2026-11-26）；HEAD `a337640` |
| Stars / Forks | 28,793 / 2,661 |
| 仓库形态 | `code_runtime`（无 data flag；发布节奏为稳定版 + 高频 alpha） |
| RepoScore | **83.9**（code 100 · builder 100 · demand 77.5 · momentum 47.7 · penalty 0） |
| 标准化标签 | `mcp-server` · `tool-calling` · `agent-skills` |
| 数据口径 | Star/Fork/Open Issues 取 GitHub API 快照；issues 新增、技术 Fork、Star 增速取 OpenDigger 2026-10 月度快照；贡献者取近 50 条 commit（`zzstoatzz` 42、`jlowin` 3、renovate/其它 Bot 3）；代码占比取 git tree；builder 分 = `jlowin`(S 3.0) + 2 位 A 级（各 1.5）+ 2 位 B 级（各 0.8）权重和 7.6 × 20，封顶 100。 |

## 1. 一句话定位

Python 生态的 MCP server/client 框架：用一个装饰器声明工具，内置 OAuth、schema 校验、订阅、后台任务、skills 代理与 CodeMode，把「写 MCP 服务」变成应用层工程问题。

## 2. 反向需求拆解

- 高频痛点集中在**生产化细节**而非入门：
  - **事件循环阻塞**：#6841（2 评论，open）首个请求在 `FastMCP._state_store` 导入 `key_value`/`beartype` 时阻塞事件循环。
  - **spec 编码歧义**：#6692 单选项 elicitation 被编码成 `const`，单选项多选被拒；#6693 整数选项被编码成整数 `enum`，规范客户端会当成自由数字。
  - **跨平台**：#6801（2 评论）`--command` 在 Windows 路径上剥掉反斜杠。
  - **校验缺口**：#6457 嵌套 OpenAPI schema 未被 `strict_input_validation` 强制执行。
  - **历史高讨论**：#956（29 评论）context 里 session id 为 None；#1348（28 评论）RemoteAuthProvider 的 OAuth discovery 指向根而非 MCP endpoint；升级检查失败类 issue 在 2026-04~07 连续出现（#4241 / #4079 / #4538，均 80+ 评论），说明发布自动化曾是主要摩擦点。
- 合入侧证据（2026-11-26 当天密集合并）：#6851 隐藏 `TaskContextSnapshot` repr 中的凭据、#6840 关闭 OAuthProxy 刷新令牌撤销竞态、#6847 拒绝无 `for_subscription` 的事件类型订阅、#6845 把 gate-closed 贡献列为 digest 决策、#6830 清洗代理的 Skills 校验警告。
- 真实需求：**MCP 从 demo 走向生产**——认证/刷新令牌安全、schema 严格校验、跨语言客户端兼容、可观测（span 嵌套）、skills 作为一等资源、Windows 兼容。

## 3. 关键架构 / 可复用做法

- **框架而非协议实现**：工具/资源/prompt 用 Python 类型注解声明；server transform（如 `ResourcesAsTools`）在协议之上做能力重塑；`skills/` 与 skills 代理把 Skill 包暴露为 MCP 资源，并兼容老协议后端（跳过 discovery 但保留有效 skills）。
- **v4.2 版本线可读出的能力方向**：
  - `CodeModeClient`（v4.2.6）包装 `Client`/`ClientGroup`，把 CodeMode 放到客户端侧执行，Agent 获得搜索/…能力；
  - `subscriptions/listen`（v4.2.5）在 2026-07-28 连接上推 tool/prompt/resource 变更事件；
  - OAuthProxy 修复「一个授权码/刷新令牌被并发兑换两次」（GHSA-78c8-3jhx-5mg7）；
  - `parent_task_spans`（v4.2.3）让后台任务 worker span 嵌套进 `tools/call` 请求，形成完整追踪；
  - 版本命名有主题（Smoke Signals / Burn After Reading / Trace Elements / Turn of Events），release note 即变更索引。
- **工程形态**：`fastmcp_slim/`、`fastmcp_remote/`、`fastmcp_tasks/`、`fastmcp_events/` 拆分子包；`skills/`、`status-site/`、`dev-docs/`；`justfile` + uv + pre-commit；README 明确 FastMCP Gateway 是同团队商业产品，开源仓负责应用层。
- **可复用做法**：server transform 组合；OAuth proxy 的原子兑换；按订阅事件类型白名单拒绝；skills discovery 的向后兼容降级；span 父子关系显式传入；敏感对象 `__repr__` 默认脱敏。

## 4. 趋势信号判定

MCP 框架正在分化出「应用层 / 网关层」：开源框架吃下 schema、auth、skills、订阅与追踪，商业网关承接多租户与流量治理。skills 被纳入 MCP 资源，说明 Agent Skills 与 MCP 两个生态在合流。标签：`mcp-server`、`tool-calling`、`agent-skills`。

## 5. 局限与适用边界

- **Python 优先**：TypeScript 版本在独立仓（`fastmcp-ts`），跨语言团队需双栈维护。
- **发布频率极高**：稳定版 + alpha 一周多次，API 面广（transform、proxy、tasks、events），生产必须锁版本并读 release note。
- **部分能力仍实验性**：`CodeModeClient` 标注 experimental；skills 代理对老协议后端是降级兼容而非等价。
- **规模与治理**：152 个 open issues；Gateway 为商业产品，需要多租户/限流/审计时不能只靠开源仓。
- **该用**：Python 技术栈快速交付 MCP server/client；需要 OAuth 代理、schema 校验、订阅、后台任务与追踪的团队；想用 skills 资源化封装工作流。
- **别用**：非 Python 主栈（改用官方 SDK 或 TS 版）；要求零商业依赖的网关场景；不能承受高频升级的保守环境。
