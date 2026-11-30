# coze-dev/coze-loop

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/coze-dev/coze-loop |
| 读取时间 | 2026-11-28 |
| 当前版本 / Commit | 最新稳定 `v1.5.1`（2026-01-20，镜像 `cozedev/coze-loop:1.5.1`）；HEAD `36b9796`（2026-11-17） |
| Stars / Forks | 5,802 / 804 |
| 仓库形态 | `code_runtime`（无 data flag；Release 节奏与代码提交明显脱节） |
| RepoScore | **57.3**（code 100 · builder 80.0 · demand 10.0 · momentum 29.0 · penalty 0） |
| 标准化标签 | `agent-eval` · `observability` · `prompt-optimization` |
| 数据口径 | Star/Fork/Open Issues 取 GitHub API 快照；issues 新增、技术 Fork、Star 增速取 OpenDigger 2026-10 月度快照（issues 新增 1、技术 Fork 8 → demand 10.0）；贡献者取近 50 条 commit（作者分散）；代码占比取 git tree；builder 分 = 5 位 B 级贡献者权重和 4.0 × 20 = 80.0。 |

## 1. 一句话定位

字节 Coze 体系开源的 Agent 优化平台：围绕 Prompt 开发、评测实验、Trace 观测三段闭环，提供从开发调试到监控的全生命周期管理，Go DDD 后端 + React 前端的多语言 monorepo。

## 2. 反向需求拆解

- 自部署摩擦是最大痛点：#729（2 评论，open 15 天）`docker compose up` 失败，原因是 `minio/minio` 镜像已从 Docker Hub 移除；#31（43 评论）Cozeloop-app 与 ClickHouse 健康检查不通过；#44（13 评论）MySQL 健康检查问题；#30（12 评论）镜像构建 apt 源脚本失败——说明依赖矩阵（MySQL/ClickHouse/MinIO/对象存储）是落地第一道坎。
- 使用层问题：#111（10 评论，open）单次调用是否存在 100 秒超时（实验数据异常）；#87（9 评论）如何控制实验中的模型并发；#57（20 评论）接入 Qwen 模型报错；#51（9 评论）prompt/trace 接口 405——模型兼容与并发治理是第二道坎。
- 合入侧证据（2026-11-06~10）：#714 沙箱 runner 环境变量、#699 在当前实验内重试已完成项、#716 恢复旧版重试兼容、#723 关闭运行中重试完成竞态、#724 把 runner 环境快照传给目标 dispatch、#726 在不支持跨表 join 的存储上改查询方式——维护重心在**评测执行的可靠性与存储兼容**。
- 真实需求：可自托管、可复现的 Agent 评测（评测集/评估器/实验）、Prompt 版本管理与 playground 对比、Trace 级可观测、模型并发与超时可控。

## 3. 关键架构 / 可复用做法

- **多语言单体仓**：`backend/` 为 Go 服务（模块路径 `github.com/coze-dev/coze-loop/backend`），`cmd/` 只做启动编排（HTTP main + MQ consumer），`api/` 用 Hertz 做参数校验与转发，`modules/` 拆 6 个 DDD 业务模块且模块间不直接互调；`frontend/` 是 Rush.js SPA（59 个包）；`idl/thrift/` 作为前后端共享契约；`release/` 管 Docker/Helm；`common/` 放 git hooks。
- **产品三段式**：Prompt development（编写、playground 调试与对比、版本管理）→ Evaluation（评测集、评估器管理、实验）→ Observability（SDK trace 上报、trace 数据观测）。
- **执行可靠性设计**：实验内重试已完成的 evaluation item；runner 环境快照随目标 dispatch 传播，保证复现；对不支持跨表 join 的存储降级查询；关闭并发刷新令牌/重试完成竞态。
- **部署**：Docker Compose 与 Kubernetes Helm 两条路径，镜像含 `coze-loop` 与 `python-faas`；README 明确开源版是商业版核心模块的开放版。
- **可复用做法**：Thrift IDL 锁前后端契约；DDD 模块隔离；评测 item 级重试 + 环境快照；trace SDK 上报；存储能力差异的查询降级。

## 4. 趋势信号判定

Agent Ops 平台正在把「Prompt 调试 → 评测 → 观测」收敛成一条闭环，开源版成为商业产品的获客与标准争夺入口。Coze Loop 的代码活跃但 Release 停滞，反映「开源核心模块跟进商业版」的典型节奏。标签：`agent-eval`、`observability`、`prompt-optimization`。

## 5. 局限与适用边界

- **发布停滞**：最近 Release 仍是 2026-01-20 的 `v1.5.1`，而主分支 2026-11 仍在提交评价/观测相关 PR；自部署用户难以判断哪些修复已进入稳定镜像。
- **自托管重**：MySQL、ClickHouse、MinIO 等依赖齐备才能跑通，Docker Hub 镜像移除类问题会直接打断安装。
- **开源版与商业版差距**：README 明示开源的是核心基础模块，企业能力（多租户、权限、配额等）主要在商业版。
- **需求信号弱**：issues 新增极少（OpenDigger 2026-10 仅 1 条），主要反馈可能走商业渠道，开源社区的故障发现能力有限。
- **该用**：需要自托管 Agent 评测/Trace/Prompt 平台且接受较重运维的团队；Go 技术栈团队做二次开发；学习评测实验与 DDD 架构。
- **别用**：只需轻量评测脚本的小团队；要求高频发版与稳定镜像承诺；无 MySQL/ClickHouse 运维能力。
