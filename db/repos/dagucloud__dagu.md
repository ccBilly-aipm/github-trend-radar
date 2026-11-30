# dagucloud/dagu

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/dagucloud/dagu |
| 读取时间 | 2026-11-28 |
| 当前版本 / Commit | 最新稳定 `v2.27.0`（2026-11-16）；HEAD `6895a0b` |
| Stars / Forks | 4,699 / 423 |
| 仓库形态 | `code_runtime`（`gpl3_license`） |
| RepoScore | **52.5**（code 100 · builder 0 · demand 73.0 · momentum 46.2 · penalty 0） |
| 标准化标签 | `long-horizon-agent` · `observability` |
| 数据口径 | Star/Fork/Open Issues 取 GitHub API 快照；OpenDigger 2026-10：participants 45、issues 新增 147、技术 Fork 33、月新增 Star 294（14 天折算 137）；builder 0 分因未命中人物库且 dagucloud 不在 `org_tier_floors`；代码占比取 git tree。 |

> 入库口径：本轮任务类型为 `P0_idea_gap`（想法「跨设备派单与执行回执核对」），按 mission 要求纳入 `indexed` 供 `idea_radar --match` 复算；RepoScore 52.5 低于通用 65 阈值，仅作质量参考。

## 1. 一句话定位

单二进制的 self-hosted workflow orchestrator：用 YAML DAG 包住既有脚本/SSH/容器/K8s 任务，提供调度、retry、human task 暂停恢复、run history，并可用 coordinator/worker 把执行铺到多台机器。

## 2. 反向需求拆解

- **执行语义与回执是近期主战场**：issue #3991（7 评论，open）`wait.http` 在条件已满足时仍永久等待——轮询型「回执确认」不可靠；#4111（2 评论，open）要求子 DAG 运行中可重试失败步骤；#3288（8 评论）反馈 v3.0 用 projects 替换 workspaces 的迁移；#2551（10 评论，已关闭）要求事件驱动的 DAG 触发；#546（68 评论）历史内存泄漏。
- **合入侧证据（2026-11-28 当天密集合并）**：#4314 上报每个 worker 与 Dagu Cloud 的连接；#4310 展示每个进程如何连接 coordinator；#4272 为被中断的 dispatch 设置等待上界；#4308 上报每个内联步骤的重试；#4305 上报 run 的 deadline；#4289 限制 Windows 进程树 kill 的时间窗；#4294 只热加载变更的 DAG 文件。
- README 说明三种部署：单机、临时 worker（共享卷）、分布式 worker（出站 gRPC 轮询 coordinator）；「coordinator 持久化 worker 上报的 run status、streamed logs 与 artifacts」；Human Tasks 可「pause a workflow for acknowledgement or typed operator input，并把响应暴露给下游步骤」。
- 真实需求：**每个 worker 的接单/重试/断线可追踪，人工确认可作为可恢复的暂停点，run history 与产物引用能对账**。

## 3. 关键架构 / 可复用做法

**对想法「跨设备派单与执行回执核对」的模块回答：**

- 命中模块：**任务事件与交付回执关联**（must）；对 **断线重投幂等与暂停恢复**（must）提供暂停/恢复与重试基础，但缺少显式幂等键 API。
- 可直接复用代码/结构：
  - `ARCHITECTURE.md` 主链路：`internal/spec`（YAML 校验）→ `internal/ir`（规范化 DAG 与持久化 run state）→ `internal/intake`（接单）→ `internal/runtime`（计划、重试、生命周期）→ `internal/persis`（文件型持久化契约）→ `internal/service/frontend`（HTTP/SSE/MCP/UI）。
  - `internal/service/coordinator/`：worker 出站 gRPC 轮询的协调端，**持久化 worker 上报的 run status、streamed logs、artifacts**——天然的回执账本落点；`internal/service/worker/` 为执行端。
  - `internal/runtime/condition.go`：wait/条件判定（`wait.http` 缺陷即在此类路径）；`internal/runtime/distributed_stale_run.go`：分布式陈旧 run 处理；`internal/runtime/agent_loop.go`：内置 Agent 循环（可作为「任务执行器」参考）。
  - `conformance/spec002_schema` ~ `spec021_mcp_read_tool`：按规范分目录的一致性测试套件，可直接改造成「回执字段/状态转移」的契约测试。
  - Human Task：README 明确可暂停等待确认/输入并把响应暴露给下游；对应「暂停后重派拦截 + 显式恢复」的产品化能力。
- **可复用做法**：以 `run ID + step name + retry attempt` 作为回执三元组；coordinator 持久化 worker 上报（status/logs/artifacts）作为收件端确认；human task 作为审批闸门；文件型 persis 适合单机/共享卷，分布式模式用 coordinator 汇总。

## 4. 趋势信号判定

轻量 self-hosted 工作流引擎正在补齐「human-in-the-loop + 分布式 worker + MCP/SSE + run history」，把运维脚本升级为可审计的派单系统；**回执与断线语义**成为从 cron 替代品走向生产平台的分水岭。标签：`long-horizon-agent`、`observability`。

## 5. 局限与适用边界

- **优点**：单二进制、无外部 DB，落地成本低；coordinator 明确持久化 worker 上报；human task 的暂停/恢复语义现成；conformance 规范套件可复用。
- **局限**：
  - **无显式幂等键 API**：重投只靠 run/step 语义与用户脚本自身幂等，无法原生表达「同一幂等键只执行一次外部副作用」。
  - `wait.http` 条件满足仍永久等待（#3991）说明轮询型回执确认仍有缺陷；分布式 coordinator/worker 相对较新，边界条件需验证。
  - **GPL-3.0**：嵌入闭源产品/多租户 SaaS 需评估传染性；商用前读 `LICENSE` 与 `LICENSING.md`。
  - 230 个 open issues；单人维护迹象明显（近 50 条 commit 中 48 条来自 `yohamta0`）。
- **该用**：单机/小团队自托管运维自动化；需要 human approval 暂停点与 run history 的任务；分布式 worker 轮询 coordinator 的轻量派单。
- **别用**：需要原生幂等键与严格「恰好一次」语义；闭源商业嵌入（GPL）；超大规模多租户调度（Dapr/Conductor 更合适）。
