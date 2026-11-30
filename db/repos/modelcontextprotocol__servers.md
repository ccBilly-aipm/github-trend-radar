# modelcontextprotocol/servers

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/modelcontextprotocol/servers |
| 读取时间 | 2026-11-28 |
| 当前版本 / Commit | 最新稳定 `v2.6.0`（2026-11-27，安全修复版）；HEAD `b502fd9` |
| Stars / Forks | 92,305 / 11,999 |
| 仓库形态 | `code_runtime`（无 data flag；License API 返回 NOASSERTION，需自行确认） |
| RepoScore | **78.0**（code 100 · builder 80.0 · demand 69.1 · momentum 58.4 · penalty 0） |
| 标准化标签 | `mcp-server` · `tool-calling` · `local-memory` |
| 数据口径 | Star/Fork/Open Issues 取 GitHub API 快照；issues 新增、技术 Fork、Star 增速取 OpenDigger 2026-10 月度快照；贡献者取近 50 条 commit（`cliffhall` 48 条，另 2 条为 github-actions）；代码占比取 git tree；builder 分 = 5 位 B 级贡献者权重和 4.0 × 20 = 80.0。 |

## 1. 一句话定位

MCP 官方参考 Server 集合：用 Everything、Fetch、Filesystem、Git、Memory、Sequential Thinking、Time 等小服务器示范协议能力与 SDK 用法，并明确「reference implementations，不是生产就绪方案」。

## 2. 反向需求拆解

- 近期最高优先级是**安全**：`v2.1.0`（2026-10-25）到 `v2.6.0`（2026-11-27）几乎每周一个安全版本；`v2.6.0` 修复 3 个 server 的 8 个漏洞，并补完 `v2.5.0` 遗留的 2 个修复；`v2.1.0` 同样修 8 个漏洞。发布节奏说明参考实现已成为攻击面样板。
- 高频讨论印证同一主题：#3537（20 评论，已关闭）对所有官方 server 的「无约束字符串参数」做安全审计；#4545（11 评论）filesystem 的 registerTool/outputSchema 重写曾导致工具调用 100% 失败；#5218（2 评论）记录 filesystem 与 everything 之间的工具契约漂移；#5636（3 评论）`interface-diff` 解析默认 base 时丢弃 git 错误、报错误导。
- 历史高讨论集中在跨平台启动与配置：#40（113 评论）Windows 上 `npx` 连接失败、#64（91 评论）NVM 环境下不工作、#447（27 评论）Windows 合法路径名不支持——说明「让 MCP server 在各环境稳定跑起来」是长期刚需。
- 真实需求：**可复制的协议契约 + 安全默认值 + 跨平台可运行**。开发者把官方 server 当「活规范」抄，但需要稳定的工具 schema 与明确的权限边界。

## 3. 关键架构 / 可复用做法

- **小而全的参考矩阵**：活跃维护的只有 7 个——Everything（prompts/resources/tools 全覆盖的自测服务器）、Fetch、Filesystem（可配置访问控制）、Git、Memory（知识图谱持久记忆）、Sequential Thinking、Time；其余（AWS KB、Brave Search、GitHub、GitLab、PostgreSQL、Puppeteer、Slack、SQLite 等）已迁往 `servers-archived` 仓。
- **多语言 SDK 对齐**：每个 server 基于官方 SDK 实现，README 直接列出 C#/Go/Java/Kotlin/PHP/Python/Ruby/Rust/Swift/TypeScript 十种 SDK，使该仓成为跨语言协议一致性的事实基准。
- **版本与发布工程**：`src/` 下按 server 分目录，`.mcp.json` 提供本仓自用的 MCP 配置，`scripts/` 管发布；Python server 采用 CalVer（如 `2026.11.27`），npm 包按 semver 递增。
- **安全修复模式**：git server 连续修复 GHSA（并发 alternates 改写导致越界读对象、`--repository` 根目录被重定向、`repo_path` 展开环境变量并泄露错误信息、Git LFS 执行仓库自身配置里的程序）；filesystem 修复 Windows 锁回滚重试计数；memory 增加原子写、配额、脱敏与破坏性操作约束（#4117 方向）。
- **可复用做法**：把「参考实现」当作契约测试集；工具参数必须做约束与输出 schema 校验；危险操作（git 配置、LFS、路径展开）默认拒绝；跨平台路径/编码早测。

## 4. 趋势信号判定

MCP 从「demo 协议」进入「安全硬化 + 契约稳定」阶段：官方参考仓的更新几乎全是漏洞修复与 schema/契约修正，而非新增 server。生态扩张交给 Registry 与社区，官方只保留少量示范。标签：`mcp-server`、`tool-calling`、`local-memory`。

## 5. 局限与适用边界

- **明确非生产就绪**：README 警告这些 server 是教学示例，使用者必须自行评估威胁模型；官方不承诺安全等级。
- **单点维护**：近 50 条 commit 中 48 条来自 `cliffhall`，bus factor 高；issue 处理速度受限于少数维护者。
- **License 口径不清**：GitHub API 返回 NOASSERTION，商用前必须读 LICENSE 原文。
- **该用**：学习 MCP 工具/资源/prompt 的规范写法；给自己的 server 做契约对照；需要 filesystem/git/memory 等最小可用参考时 fork 后加固。
- **别用**：直接放到生产或暴露到不可信网络；面向高并发多租户场景；需要长期 SLA 与安全背书的商业集成。
