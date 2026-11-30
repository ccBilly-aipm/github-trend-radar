# Portkey-AI/gateway

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/Portkey-AI/gateway |
| 读取时间 | 2026-11-28 |
| 当前版本 / Commit | 最新稳定 `v1.15.2`（2026-01-12）；HEAD `669825c`（最后 push 2026-11-20）；Gateway 2.0 处于 pre-release 分支 |
| Stars / Forks | 13,459 / 1,405 |
| 仓库形态 | `code_runtime`（`stale_releases`） |
| RepoScore | **47.1**（code 100 · builder 0 · demand 54.3 · momentum 42.7 · penalty 0） |
| 标准化标签 | `mcp-gateway` · `observability` · `tool-calling` |
| 数据口径 | Star/Fork/Open Issues 取 GitHub API 快照；OpenDigger 2026-10：participants 45、issues 新增 14、技术 Fork 198、月新增 Star 202（14 天折算 94）；builder 0 分因未命中人物库且 Portkey-AI 不在 `org_tier_floors`；代码占比取 git tree。 |

> 入库口径：本轮任务类型为 `P0_idea_gap`（想法「多客户端模型网关协议回归」），按 mission 要求纳入 `indexed` 供 `idea_radar --match` 复算；RepoScore 47.1 低于通用 65 阈值，仅作质量参考。

## 1. 一句话定位

TypeScript 的 AI Gateway：用 OpenAI 兼容 API 路由多 provider LLM，统一处理 SSE streaming、tool calls、重试/回退、guardrails 与请求日志，并提供 MCP Gateway。

## 2. 反向需求拆解

- **流式与 guardrail 的边界条件是主要缺陷源**：#1879（2 评论，open）jsonSchema guardrail 用非贪婪正则在嵌套 JSON 上提前截断；#1787（3 评论，open）要求并行搜索的 MCP online-grounding 插件；#1459（2 评论，open 365 天）prompt 内容会触发 403；#1341（2 评论，open 439 天）GROQ/Cerebras 的 `max_tokens` 映射疑问——都是「请求/响应格式在不同 provider 下不一致」的具体表现。
- **安全默认值近期才补**：最近提交连续做 `add auth validation for public routes`、`remove admin token default`、`disable logs when admin token not set`、`redact provider options in logs`——说明公开路由鉴权与日志脱敏曾是风险点。
- **发布节奏与代码活跃脱节**：最新 Release 停留在 2026-01-12 的 `v1.15.2`，而主分支 2026-11 仍在提交；README 顶部标注 Gateway 2.0（Pre-Release）会把企业核心并入开源。自部署用户难以判断哪些修复进入稳定版。
- 真实需求：多 provider 的**参数映射、SSE 流转换、tool-call 序列化、错误归类**要可断言；guardrail 不能误伤合法 JSON；公开路由默认安全、日志默认脱敏。

## 3. 关键架构 / 可复用做法

**对想法「多客户端模型网关协议回归」的模块回答：**

- 命中模块：**流式响应与工具调用的契约回放**（must，属部分覆盖）；同时可作为「按请求关联客户端与上游错误」的候选（`observability`）。
- 可直接复用代码：
  - `src/handlers/streamHandler.ts`：SSE/二进制流的 buffer 解析（`readUInt32BE` 长度前缀、按 boundary 切块、UTF-8 增量 decode），适合作为「流在哪一跳结束」的观察点。
  - `src/handlers/streamHandlerUtils.ts`：multipart/form-data 与 JSONL 行的 buffer 维护、boundary 检测——处理 provider 特有流格式的底层工具。
  - `src/handlers/responseHandlers.ts`：按 `stream-${responseTransformer}` 选择 provider 响应转换器，支持 JSON→SSE 转换、cache hit 的流式返回、错误响应归类。
  - `src/handlers/retryHandler.ts`：`async-retry` + `AbortController` 超时（`timeout_error`）+ `statusCodesToRetry`，可复用为上游中途断流/超时的重试策略。
  - `src/providers/`：78 个 provider 目录（请求/响应适配器），是「同一 OpenAI 请求映射到不同上游」的现成语料。
  - `src/middlewares/log/index.ts`：SSE 广播日志、header 脱敏（`[REDACTED]`），可作为回放时的证据旁路；`src/middlewares/requestValidator` 管请求校验。
- **测试现状**：仓库有 `tests/unit/src`、`tests/integration/src` 与 `src/tests/resources`（`requestTemplates.ts`、`constants.ts`），但**未发现 VCR/录制回放式的 fixture 套件**；要满足「同一组样例回放断言结束帧与错误类型」，需要自行补 fixture 层。
- **可复用做法**：provider transformer 注册表 + SSE buffer 解析 + retry policy 三者组合，可快速搭出跨 provider 的流式契约测试骨架；日志脱敏中间件可在录制时先做敏感信息过滤。

## 4. 趋势信号判定

AI Gateway 的差异化正从「路由多少模型」转向 **guardrail 正确性、默认安全、流式协议一致性与可观测**；MCP Gateway 成为新的接入面。Portkey 的 2.0 把企业核心并回开源，说明网关层竞争进入「开源能力完整度」阶段。标签：`mcp-gateway`、`observability`、`tool-calling`。

## 5. 局限与适用边界

- **优点**：流式 buffer 解析、provider transformer、重试/超时与日志脱敏代码可直接复用；78 个 provider 适配器是跨协议语料。
- **局限**：
  - **缺现成契约回放设施**：没有 VCR/fixture 级录制回放，模块 2 只能算部分覆盖，需要自建断言层。
  - Release 停滞在 `v1.15.2`（2026-01），主分支修复未进稳定版；Gateway 2.0 仍是 pre-release，接口可能变动。
  - 359 个 open issues，guardrail 边界与公开路由鉴权近期才加固；日志/请求 ID 关联没有像 LiteLLM 那样明确的 `call_id` 体系（未验证到稳定请求级关联头）。
- **该用**：TypeScript 技术栈、需要快速接多 provider 并复用 SSE/provider 转换代码；需要 guardrails + MCP Gateway 的网关；愿意自建 fixture 回放层。
- **别用**：需要开箱即用的协议回归套件（优先 LiteLLM 的 VCR 设施）；要求稳定 Release 与长期语义承诺；对 2.0 企业合并条款与许可边界敏感的商业改造。
