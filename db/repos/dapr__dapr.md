# dapr/dapr

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/dapr/dapr |
| 读取时间 | 2026-11-28 |
| 当前版本 / Commit | 最新稳定 `v1.19.2`（2026-11-19）；HEAD `35d4f50`（`master`） |
| Stars / Forks | 26,225 / 2,191 |
| 仓库形态 | `code_runtime`（无 data flag） |
| RepoScore | **43.1**（code 100 · builder 0 · demand 45.2 · momentum 33.9 · penalty 0） |
| 标准化标签 | `long-horizon-agent` · `observability` · `security-guardrails` |
| 数据口径 | Star/Fork/Open Issues 取 GitHub API 快照；OpenDigger 2026-10：participants 66、issues 新增 34、技术 Fork 24、月新增 Star 78（14 天折算 36）；builder 0 分因未命中人物库且 dapr 不在 `org_tier_floors`；代码占比取 git tree。 |

> 入库口径：本轮任务类型为 `P0_idea_gap`（想法「跨设备派单与执行回执核对」），按 mission 要求纳入 `indexed` 供 `idea_radar --match` 复算；RepoScore 43.1 低于通用 65 阈值，仅作质量参考。

## 1. 一句话定位

Kubernetes/edge 的 portable 分布式运行时：用 sidecar 提供 Durable Workflow（基于 durabletask-go）、Actors、Pub/Sub、状态管理与访问策略，把长任务、事件驱动与安全服务调用做成跨语言原语。

## 2. 反向需求拆解

- **工作流可查询/可关联**：#11100（7 评论，open）要求 ListInstanceIDs 支持服务端 status 与创建时间过滤——排障时需要按状态/时间窗口找回任务；#10168（8 评论，closed）已实现 per-actor-type state store 绑定；#3664（33 评论，长期）同一 Topic 多路由订阅；#10352（2 评论，open）`Scheduler.currentActorTypes` 数据竞争可打挂 daprd。
- **合入侧证据（2026-11-26~27）**：#11261 把 run 的 start-event tags 交给 event sink（事件与运行实例关联）；#11180 将 workflow actor 类型绑定到 `spec.workflow.stateStore`；#11104 actors 绑定 state store；#11248 修复 Anthropic tool-call-only 轮次并测试 OpenAI federation；#11171 修复 scheduler 被覆盖 job 的 inflight gauge 泄漏。
- README 明示能力：Workflow 支持 task chaining、fan-out/fan-in、monitors、human-in-the-loop external events、compensation、durable timers、retry policies、child workflows、多应用工作流、版本化；管理面支持 **list、history、suspend、resume、terminate、rerun、raise event、purge**。
- 真实需求：**任务实例可暂停/恢复、事件可回溯、跨应用活动可关联、掉线后进度不丢**，并且这些能力对任意语言可用。

## 3. 关键架构 / 可复用做法

**对想法「跨设备派单与执行回执核对」的模块回答：**

- 命中模块：**任务事件与交付回执关联**（must）；并对 **断线重投幂等与暂停恢复**（must）提供原语。
- 可直接复用代码/接口：
  - `dapr/proto/runtime/v1/dapr.proto`：`StartWorkflow` / `GetWorkflow` / `PurgeWorkflow` / `TerminateWorkflow` / `PauseWorkflow` / `ResumeWorkflow` / `RaiseEventWorkflow`（Alpha1 与 Beta1 双版本）——派单、查询、暂停、恢复、外部回执事件都是 RPC。
  - `pkg/runtime/wfengine/`：Workflow 引擎；README 说明内部依赖 `dapr/durabletask-go`，以 actor 为后端（`dapr.actors/v1-alpha`），worker 通过 **work-item stream** 接单。
  - `pkg/runtime/wfengine/state/`：工作流状态装载/校验/版本（`load.go`、`state.go`、`version.go`），是「执行历史持久化」的落点。
  - `pkg/actors/reminders`、`pkg/actors/timers`、`pkg/placement`：离线重试、定时唤醒、actor 放置；`pkg/outbox`、`pkg/scheduler`、`pkg/resiliency`、`pkg/retry`、`pkg/encryption`、`pkg/acl`：投递、重试、加密与访问控制原语。
  - #11261 的 event sink start-event tags + #11180 的 workflow state store 绑定：把「哪个事件触发了哪个 run」与「run 的状态存在哪里」显式化。
- **可复用做法**：用 workflow instance ID 作为跨设备任务编号；用 `RaiseEventWorkflow` 承载收件端/人工确认；用 `GetWorkflow` + history 做审计；用 Pause/Resume 实现「暂停后重派被拦截」；用 actor reminders 处理设备离线后的重试；用 access policy 限定哪些应用能调用哪些 workflow/activity。

## 4. 趋势信号判定

分布式运行时正在把 Agent 工作流纳入基础设施层：durable workflow + actors + pub/sub + 访问策略成为「跨设备派单」的通用底座；**事件历史与运行标签**正在变成回执与审计的标准接口。标签：`long-horizon-agent`、`observability`、`security-guardrails`。

## 5. 局限与适用边界

- **优点**：模块 3 的「实例 ID + RaiseEvent + History + Pause/Resume」是完整原语组合；模块 2 有 pause/resume 与 actor reminder，可与幂等键组合。
- **局限**：
  - Dapr 提供**原语而非回执产品**：没有「收件端签收」表，需要你把 workflow 状态、事件与产物引用映射成回执账本。
  - 依赖 sidecar、placement、actor state store 与 Kubernetes/容器环境；单机简单任务过重。
  - Workflow API 仍有 Alpha1/Beta1 双版本，升级需关注兼容；513 个 open issues。
  - 幂等最终取决于应用侧（instance ID 复用语义 + 业务键），Dapr 不替业务做「只执行一次外部副作用」。
- **该用**：K8s/edge 环境下跨应用、跨设备的 durable 派单与回执；需要 pause/resume、外部事件、历史审计与访问策略的 Agent 运行时。
- **别用**：单机轻量自动化（Dagu 更合适）；没有 K8s/运维能力的团队；期望开箱即用的回执 UI 与签收台账。
