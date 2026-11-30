# browser-use/browser-use

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/browser-use/browser-use |
| 读取时间 | 2026-11-28 |
| 当前版本 / Commit | 最新稳定 `1.0.9`（2026-11-26）；HEAD `456ff15` |
| Stars / Forks | 122,245 / 13,677 |
| 仓库形态 | `code_runtime`（无 data flag；tag 不带 `v` 前缀） |
| RepoScore | **75.8**（code 100 · builder 80.0 · demand 52.4 · momentum 68.6 · penalty 0） |
| 标准化标签 | `browser-automation` · `computer-use` · `mcp-server` |
| 数据口径 | Star/Fork/Open Issues 取 GitHub API 快照；issues 新增、技术 Fork、Star 增速取 OpenDigger 2026-10 月度快照；贡献者取近 50 条 commit（`gregpr07` 44、`sarath-menon` 6）；代码占比取 git tree；builder 分 = 5 位 B 级贡献者权重和 4.0 × 20 = 80.0。 |

## 1. 一句话定位

开源 Python 浏览器 Agent 库 + Browser Use Cloud：用自然语言驱动真实浏览器完成任务，同时提供托管 agent、stealth 浏览器与 hosted API，形成「本地库 / CLI / 云」三条路径。

## 2. 反向需求拆解

- 高频问题围绕**长会话可靠性与成本**：
  - #5803（4 评论，open 74 天）`js()` runner 整段会话静默返回空结果（疑似 Runtime.evaluate detach）；
  - #6543（3 评论，已关闭）Claude 走 OpenRouter/Bedrock 时未请求 prompt caching，每一步按全价计费；
  - 历史高频集中在浏览器本身：#839（41 评论）Chromium 卡死需人工解锁、#1020（37 评论）首步空白页、#442（37 评论）无法解析响应。
- 合入侧证据（2026-11-24~27）：#6493 每个 core 用 pytest-xdist 并行跑；#6546 为 OpenRouter/Bedrock/ChatOpenAI 路由缓存 Claude；#6540/#6537 `rotate_proxy()` 在同一云浏览器上换出口 IP 且保留 tabs/cookies/logins；#6526 CLI 与 CLI-MCP 在用户 Chrome 开启远程调试后接管。
- 真实需求：**无 API 网站的执行闭环**必须同时满足可解释（每步截图/DOM）、可恢复（会话不静默失败）、可负担（缓存与判题成本）、不易被封（stealth/代理轮换）、可集成（MCP/CLI/SDK）。

## 3. 关键架构 / 可复用做法

- **三路径产品结构**：Path 1 全托管 Cloud（托管 agent + stealth + profiles/recordings）；Path 2 CLI（`browser-use` 命令）；Path 3 Python Library（本地运行 `Agent(task)`）。默认模型 `bu-4.0` 走 Browser Use gateway，默认浏览器为云浏览器，运行结束即停。
- **成本控制**：每次 run 由用户自己的模型做 judge，多一次低强度请求校验任务并填 `result.judged`；缓存命中让 judge 复用 run 缓存而非重复计费（1.0.8）；provider 侧 prompt cache 覆盖 OpenRouter/Bedrock/ChatOpenAI（#6546）。
- **长任务超时设计**：1.0.7 起 MCP 调用不再 60 秒硬超时，`browser_exec` 在 50 秒先返回「到目前为止的输出」，把长任务变成可续期流，而不是直接失败。
- **会话与身份保持**：`rotate_proxy(country=...)` 只换出口 IP，保留 tabs、cookies、登录态；CLI/CLI-MCP 可接管用户已登录的 Chrome（远程调试模式）。
- **工程面**：`browser_use/` 主包、`skills/`、`server.json`（MCP 元数据）、`examples/`、`docker/`、`CLOUD.md`、`MIGRATING.md`；CI 分 core 并行测试。
- **可复用做法**：judge-as-extra-turn + 缓存；长任务「先回部分结果再续」；代理轮换保持会话；本地浏览器接管；MCP 接口暴露长任务。

## 4. 趋势信号判定

浏览器 Agent 正从「库」变成「云 + 本地 + MCP」的产品矩阵：竞争点转向 stealth、成本、可观测与登录态复用，而不仅是页面解析准确率。标签：`browser-automation`、`computer-use`、`mcp-server`。

## 5. 局限与适用边界

- **商业依赖重**：云浏览器、stealth、hosted agent、默认模型都指向 Browser Use Cloud；纯本地/自托管能力有限。
- **合规风险**：stealth 与代理轮换用于绕过封锁时，可能违反目标站点 ToS；自动化操作需评估法律与账号风险。
- **稳定性仍未收敛**：js() 静默失败、Chromium 卡死等长尾问题说明浏览器环境噪音大；生产必须加超时、重试与人工兜底。
- **单点维护**：44/50 条抽样 commit 来自 `gregpr07`；597 个 open issues，响应压力大。
- **该用**：无 API 网站的表单填写、信息采集、流程编排原型；需要托管 stealth 与规模化浏览器时用 Cloud；需要 MCP/CLI 快速接入 Agent。
- **别用**：高风险不可逆操作（支付、删除、发送）无人工审批；合规敏感站点；本可用官方 API 完成的集成。
