# bytedance/deer-flow

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/bytedance/deer-flow |
| 读取时间 | 2026-11-28 |
| 当前版本 / Commit | 最新稳定 `v2.2.0`（2026-11-04）；HEAD `712feb5` |
| Stars / Forks | 85,883 / 12,133 |
| 仓库形态 | `code_runtime`（无 data flag） |
| RepoScore | **85.0**（code 100 · builder 94.0 · demand 77.5 · momentum 62.3 · penalty 0） |
| 标准化标签 | `long-horizon-agent` · `multi-agent` · `agent-skills` · `agent-sandbox` |
| 数据口径 | Star/Fork/Open Issues 取 GitHub API 快照；issues 新增、技术 Fork、Star 增速取 OpenDigger 2026-10 月度快照；贡献者取近 50 条 commit（作者分散，无单一主导）；代码占比取 git tree；builder 分 = `WillemJiang`(A 1.5) + 4 位 B 级（各 0.8）权重和 4.7 × 20 = 94.0。 |

## 1. 一句话定位

字节开源的 long-horizon SuperAgent harness：用子代理、长期记忆、沙箱、Skills 与消息网关，把「几分钟到几小时」的研究/编码/创作任务做成可部署、可运营的平台。

## 2. 反向需求拆解

- 当前最高讨论度的开放 issue 是架构级诉求：#3633（8 评论，open 163 天）提出「AgentOS：四表记忆架构」用于长期任务——说明**长期记忆的数据模型仍是未解难题**。
- 近期缺陷集中在部署与模型接入：#8707（2 评论）Helm 自带 PostgreSQL 在 root-owned volume 上初始化失败；#8684（2 评论）要求把 NVIDIA NIM 作为 OpenAI 兼容 provider 加进 setup wizard。
- 合入侧证据（2026-11-28 当天）：#8607 支持从飞书私聊发起任务；#8728 增加 MiniMax-M3.1-Flash 预设；#8713 修复 Helm PG 初始化；#8751 拒绝不完整 CSV 导入；#8742 替换当前任务时清理废弃 todo；#8704 统计子代理批量子项用量。
- v2.2.0 release note 直接点明需求：**operating at scale and delegating with trust**——目标驱动的定时工作流、多 owner 公平执行、多 Gateway 实例、全栈插件、可验证引用的检索、凭据加密与 fail-closed 默认值；自 2.1 以来合并 1068 个 PR。
- 真实需求：长任务稳定执行、团队多人共享、企业 IM 入口、模型可替换、沙箱隔离、可审计与可回滚。

## 3. 关键架构 / 可复用做法

- **harness 组件化**：README 的能力表把 Sandbox（workspace 文件工具、隔离 shell、上传/输出）、Sub-Agents（任务委派、可选 SQLite checkpoint 历史）、Long-Term Memory、Skills & Tools（内置工具、脚本工作流、Claude Code 集成）、消息网关拆成可独立替换的模块。
- **部署形态**：`backend/`（Python 3.12+）、`frontend/`（Node 22+）、`docker/`、`deploy/`（含 Helm）、`contracts/`、`extensions_config.example.json`；`make docker-init` 拉沙箱镜像。
- **多实例与公平性**：v2.2 要求 `GATEWAY_WORKERS > 1` 或多实例时必须启用 Redis stream bridge，内存 bridge 不再支持多进程；新增 `channels.leader_lease` 保证 IM 渠道单 leader；调度器增加 `max_concurrent_runs_per_user`（默认 2）限制单 owner 并发。
- **安全默认值**：IM 凭据与 MCP OAuth refresh token 用 `DEER_FLOW_CREDENTIALS_KEY`（Fernet，可逗号分隔轮换）做静态加密；本地 dev 默认只绑 loopback；委派的 `web_fetch`/`web_capture` 后端会拦截 loopback/私网默认地址；工具授权覆盖 middleware 工具。
- **沙箱抽象**：本地 Docker、`boxd` 机器、BytePlus veFaaS 云沙箱（SigV4 控制面、可选 TOS 挂载）三类 provider；工作区文件工具与隔离 shell 由 sandbox 统一提供。
- **可复用做法**：多实例 IM 网关的 leader lease + Redis stream；按 owner 的并发配额；凭据静态加密与轮换；沙箱 provider 抽象；子代理 checkpoint 历史；fail-closed 的 URL/私网策略。

## 4. 趋势信号判定

Super-agent harness 正在「平台化」：从单机深研究框架，演进为带多租户、多实例、凭据治理、沙箱 provider、可验证引用与 IM 入口的部署级平台。竞争点从「能否完成任务」转向「能否在团队规模下可信地委派」。标签：`long-horizon-agent`、`multi-agent`、`agent-skills`、`agent-sandbox`。

## 5. 局限与适用边界

- **部署重**：需要 PostgreSQL、Redis（多实例）、沙箱镜像与对象存储等；Helm/PG 初始化类问题说明自托管门槛不低。
- **破坏性变更频繁**：v2.2 明确列出多项 breaking changes（绑定地址、凭据迁移、调度器契约、线程删除级联），升级必须读 CHANGELOG 并做迁移演练。
- **安全假设**：默认面向本地可信环境，运行时工具审批默认关闭（Gateway 启动仅告警）；接入不可信用户必须自行开启审批与隔离。
- **问题规模**：977 个 open issues；维护者分散，单点响应不确定。
- **该用**：需要自托管长任务研究/编码/内容流水线的团队；需要飞书等 IM 入口与多实例网关；需要沙箱隔离与凭据治理。
- **别用**：一次性简单自动化；没有运维能力的小团队；要求稳定 API 与低频破坏性变更的生产系统。
