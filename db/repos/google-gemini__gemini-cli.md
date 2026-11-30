# google-gemini/gemini-cli

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/google-gemini/gemini-cli |
| 读取时间 | 2026-11-28 |
| 当前版本 / Commit | 最新稳定 `v0.71.1`（2026-11-24，patch）；HEAD `60f8082` |
| Stars / Forks | 109,255 / 15,020 |
| 仓库形态 | `code_runtime`（无 data flag） |
| RepoScore | **81.8**（code 100 · builder 94.0 · demand 63.5 · momentum 63.8 · penalty 0） |
| 标准化标签 | `coding-agent` · `cli-workflow` · `agent-harness` · `agent-skills` |
| 数据口径 | Star/Fork/Open Issues 取 GitHub API 快照；issues 新增、技术 Fork、Star 增速取 OpenDigger 2026-10 月度快照；贡献者取近 50 条 commit 样本（Bot 占比 18%，为 release robot）；代码占比取 git tree；builder 分 = `jacob314`(A 1.5) + 4 位 B 级（各 0.8）权重和 4.7 × 20 = 94.0。 |

## 1. 一句话定位

Google 的终端编码 Agent 发行版：TypeScript monorepo（core / cli / a2a-server / sdk / VS Code companion），用 MCP、Extensions、hooks 与 skills 把 Gemini 接进本地工程流。

## 2. 反向需求拆解

- README 首屏已明确产品边界：仅面向 **Gemini Code Assist Standard / Enterprise** 与 Cloud 上的 Code Assist for GitHub；个人免费额度与 Google AI Pro/Ultra 已于 2026-06-18 迁移到 Antigravity CLI，且明确「未针对 Gemini 4 系列调优」。这本身就是最大的用户诉求变化：企业内落地的可治理终端 Agent。
- 近 30 天仍有回复的老 issue 暴露真实痛点（创建于 2026Q1，持续更新到 2026-11-28）：
  - **子代理可靠性/诚实性**：#22323（14 评论）子代理 MAX_TURNS 被上报为 GOAL success，掩盖中断；#21968（7 评论）抱怨 Gemini 对 skills 与 sub-agents 使用不足。
  - **行为治理**：#22672（3 评论）要求 Agent 主动阻止破坏性操作；#23571（3 评论）模型频繁在随机路径创建临时脚本。
  - **工具规模上限**：#24246（3 评论）工具数超过 128 时返回 400。
  - **浏览器子代理配置不生效**：#22267（5 评论）Browser Agent 忽略 settings.json 覆盖。
- 合入侧证据：2026-11-25 合入的 #30454（MCP OAuth 强制 origin 一致）、#30451（检查 shell wrapper 变体中的命令替换与策略）、#30441（扩展安装/更新时覆盖全部内容并征得同意）——维护重心正从「加功能」转向「安全与策略一致性」。
- 真实需求：企业级可审计终端 Agent（MCP + 扩展 + skills + hooks）、子代理状态如实上报、危险操作可拦截、工具规模可扩展。

## 3. 关键架构 / 可复用做法

- **monorepo 分层**：`packages/core`（Agent Loop、工具、MCP OAuth）、`packages/cli`、`packages/a2a-server`、`packages/sdk`、`packages/vscode-ide-companion`、`packages/devtools`；`evals/`、`integration-tests/`、`memory-tests/`、`perf-tests/` 分层的测试矩阵，说明质量门禁按能力域拆开。
- **扩展面**：MCP server 在 `~/.gemini/settings.json` 配置；Extensions 可打包并共享 MCP servers 与配置；hooks 对命令名做环境变量前缀归一化（#30448）；skills 默认开启并可在对话中隐藏设置项（#16734 方向）。
- **三通道发布**：stable / preview / nightly（`v0.71.0-nightly.20261124`），release robot 自动 cherry-pick、bump 版本，patch 版本可独立发（`v0.71.1`）。
- **可复用做法**：MCP OAuth 的 origin 一致性校验；shell wrapper 变体扫描（防命令替换绕过）；扩展安装二次确认覆盖全部 payload；IDE CLI 路径在 cmd.exe 下的引号处理。这些是所有终端 Agent 都会踩的安全/兼容坑。

## 4. 趋势信号判定

终端 Coding Agent 已进入「平台化 + 治理化」阶段：竞争点从模型能力转向 MCP/扩展/skills 生态、hooks 策略、子代理可观测性与企业合规。Google 把个人用户迁往 Antigravity CLI、把 gemini-cli 收窄为企业 Code Assist 载体，是这一趋势的直接信号。标签：`coding-agent`、`cli-workflow`、`agent-harness`、`agent-skills`。

## 5. 局限与适用边界

- **许可与可用性收缩**：仅 Enterprise Code Assist / Code Assist for GitHub；无免费层与 Google AI 计划；未针对 Gemini 4+ 优化。个人开发者跟进的性价比显著下降。
- **规模带来的维护压力**：749 个 open issues、issue 流水极大，PR 里 fix 占比高；子代理 MAX_TURNS 误报类问题说明状态机尚未完全收敛。
- **安全面宽**：MCP + Extensions + hooks + shell 执行叠加，必须配合企业策略；浏览器子代理仍有配置不生效的缺陷。
- **该用**：已在 Gemini Code Assist 企业合同内、需要 MCP 丰富生态与 hooks 治理、需要 VS Code/终端一致体验的团队。
- **别用**：个人免费/Pro 用户（应看 Antigravity CLI）；以非 Gemini 模型为主的栈；只想要轻量 CLI 脚本的场景。
