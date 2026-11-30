# openai/codex

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/openai/codex |
| 读取时间 | 2026-11-28 |
| 当前版本 / Commit | 最新稳定 Release `rust-v0.172.0`；最新预发布 `0.174.0-alpha.9`（2026-11-27）；HEAD `8cae463` |
| Stars / Forks | 136,652 / 21,660 |
| 仓库形态 | `code_runtime` |
| RepoScore | **100.0**（code 100 · builder 50.0 · demand 100 · momentum 100 · penalty 0；v1.1.0 校准：含 `openai` S 级官方组织保底权重 2.5x） |
| 标准化标签 | `coding-agent` · `cli-workflow` · `agent-sandbox` |
| 数据口径 | Star/Fork/Open Issues 取 GitHub API；issues 新增、技术 Fork、Star 增速取 OpenDigger 2026-10 月度快照；活跃贡献者取近 30 天 100 条 commit 样本（15 位人类作者，样本上限截断）；代码占比取 git tree 快照。 |

## 1. 一句话定位

OpenAI 开源的本地 Coding Agent（Rust 核心），覆盖 CLI、IDE 扩展、桌面 App 与云端 Codex Web 的统一代码代理体验，Apache-2.0 开源。

## 2. 反向需求拆解

- **成本与额度**是最大规模痛点：#28756 后端 404（1,124 评论）、#14593「tokens 烧得极快」（630 评论）、#28879 每 token 成本涨 10–20 倍（211 评论）——用户需要可预测的账单与透明的用量。
- **危险操作的可控性**：#59060 让它重启服务器，结果毁掉 systemd、容器、跑了随机脚本，损失 1 万美元以上（440 评论，已关闭）。这是「Agent 执行力越强，审批与回滚越刚需」的典型案例。
- **多端与可观测**：Linux 桌面（#11023 207 评论）、Intel Mac（#10410 190 评论）、远程开发（#10450 179 评论）、桌面端 token 用量指示器缺失（#23794 172 评论）。
- **本地资源治理**：#8647 指出 SQLite feedback logs 一年可写约 640TB、快速消耗 SSD 寿命——常驻本地代理的日志与存储需要上限与轮转。
- 真实需求：成本可预测、危险操作可审计可回滚、跨平台一致、上下文与用量透明、本地资源不失控。

## 3. 关键架构 / 可复用做法

- **Rust workspace + 多入口**：6,218 个 `.rs` 文件；CLI、IDE extension、Desktop App、app-server/SDK 共用核心；安装走 install.sh / npm / brew / GitHub Releases（多平台二进制，单 Release 有 196 个 assets）。
- **认证双轨**：Sign in with ChatGPT（Plus/Pro/Business/Edu/Enterprise）或 API key；降低个人用户上手门槛，同时保留企业接入路径。
- **安全模型**：以沙箱与审批模式约束工具执行（exec/apply_patch）；支持仓库级 `AGENTS.md` 指令与 MCP 扩展；这些都是「让 Agent 在真实工程里可控执行」的可复用骨架。
- **发布工程**：0.174.0-alpha.x 高频预发布，说明主干持续集成与多平台构建矩阵成熟；稳定版与预发布分离，便于企业锁定版本。
- **可复用做法**：核心运行时 + 多前端（CLI/IDE/Desktop/SDK）；按工具调用粒度做审批与沙箱；把用量/成本暴露到 UI；用 AGENTS.md 统一仓库约定；为本地日志设置硬上限。

## 4. 趋势信号判定

终端/IDE/桌面/云统一 Agent Runtime 已成定局；沙箱与审批从「可选项」变成默认项；成本可观测性成为产品竞争点；Rust 带来性能与单二进制分发优势。标签：`coding-agent`、`cli-workflow`、`agent-sandbox`。

## 5. 局限与适用边界

- 开源的是本地客户端与运行时，核心模型服务仍依赖闭源 ChatGPT 后端；无法完全自托管。
- Issue 总量约 4.3 万（含关闭），重复与关闭噪声大；预发布节奏极快，回归与版本兼容风险高（最新页以 alpha 为主）。
- 本地日志/存储治理仍未闭环（#8647），高危操作仍需更强的审批与回滚设计（#59060）。
- v1.1.0 评分校准说明：已通过 `org_tier_floors` 给 `openai` 官方仓补充 2.5x（50 分）保底背书，总分修正为 85.0；code 分 100 来自 15 位人类作者样本，实际贡献者更多，后续运行 `harvest_builders.py` 后将接入真实维护者权重。
