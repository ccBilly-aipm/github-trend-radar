# conductor-oss/conductor

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/conductor-oss/conductor |
| 读取时间 | 2026-11-28 |
| 当前版本 / Commit | 最新稳定 `v3.34.5`（2026-11-26）；HEAD `f7c6772` |
| Stars / Forks | 32,520 / 1,090 |
| 仓库形态 | `code_runtime`（无 data flag） |
| RepoScore | **45.4**（code 100 · builder 0 · demand 46.5 · momentum 43.7 · penalty 0） |
| 标准化标签 | `long-horizon-agent` · `observability` |
| 数据口径 | Star/Fork/Open Issues 取 GitHub API 快照；OpenDigger 2026-10：participants 45、issues 新增 31、技术 Fork 29、月新增 Star 225（14 天折算 105）；builder 0 分因未命中人物库且 conductor-oss 不在 `org_tier_floors`；代码占比取 git tree。 |

> 入库口径：本轮任务类型为 `P0_idea_gap`（想法「跨设备派单与执行回执核对」），按 mission 要求纳入 `indexed` 供 `idea_radar --match` 复算；RepoScore 45.4 低于通用 65 阈值，仅作质量参考。

## 1. 一句话定位

Netflix 出身的开源 durable workflow / Agent 执行引擎：把循环、分支、fan-out、tool calls、审批、重试与取消变成可持久化、可检查的执行历史，并提供 idempotency key、pause/resume 与多语言 SDK。

## 2. 反向需求拆解

- **队列语义与「恰好一次」是长期战场**：近期 issue 直接指向 ack/租约与重复执行——#1830（2 评论，open）MySQLQueueDAO 的 processAllUnacks 调度静默死亡；#1717（3 评论）SnakeYAML 反序列化可被 tag injection；#1858（2 评论）镜像 nginx 需重建以取 CVE 修复；#752（2 评论，open）命名空间从 `com.netflix.conductor` 迁移的 Epic。
- **历史与状态语义**：#1081（12 评论，open）要求周期清理已终止工作流历史，避免无限增长；#1422（11 评论）手动中止子工作流会让父工作流显示 FAILED 而非 TERMINATED；#588（10 评论，open）PostgresLockDAO 不支持递归锁导致卡死；#53（10 评论）即便设置 Redis 锁，人工任务仍被调度两次。
- **合入侧证据（2026-11-25~27）**：#1884 让 SQL 队列的 unack 超时精确；#1772 在消息被取走时启动 unack 租约；#1882 拆分 continuation service、引入 WorkflowDriver、JOIN 唤醒；#1864 给出 native protocol 的 TLA+ 规格；#1792 加固 SnakeYAML；#1821 修复名字含冒号的 schedule 首跑被丢弃。
- 真实需求：**断线/重投下只有一次外部副作用**、每次尝试可追溯、暂停/恢复/终止语义明确、任务事件能关联到具体 worker 与最终交付。

## 3. 关键架构 / 可复用做法

**对想法「跨设备派单与执行回执核对」的模块回答：**

- 命中模块：**任务事件与交付回执关联**（must）；同时强相关 **断线重投幂等与暂停恢复**（must）。
- 可直接复用代码/模型：
  - `core/src/main/java/com/netflix/conductor/core/execution/StartWorkflowInput.java`：`workflowId`、`correlationId`、`idempotencyKey`、`idempotencyStrategy` 四个字段，构成「派单编号 + 幂等键 + 关联 ID」的原生三元组。
  - `common/src/main/java/com/netflix/conductor/common/metadata/workflow/IdempotencyStrategy.java`：`FAIL` / `RETURN_EXISTING` / `FAIL_ON_RUNNING` 三种策略，可直接映射「重投返回原单 / 重投拒绝 / 运行中拒绝」。
  - `core/.../execution/WorkflowExecutor.java`：`startWorkflowIdempotent(...)`、`pauseWorkflow(...)`、`resumeWorkflow(...)`、`retry(workflowId, resumeSubworkflowTasks)`——暂停后重派与后台重试的拦截点在引擎侧。
  - `common/.../metadata/tasks/Task.java`：`taskId`、`referenceTaskName`、`retryCount`、`workerId`、`status`、`outputData`——每次尝试的接单设备、尝试编号、状态与产物引用可逐条落盘。
  - 事件与监听：`core/.../events/`（`DefaultEventProcessor`、`EventQueues`、`EventQueueManager`、`SimpleActionProcessor`）与 `core/.../listener/`（`WorkflowStatusListener`、`TaskStatusListener`）可把终态推送给收件端。
  - 队列可靠性：`core/.../dao/JdbcWorkflowMessageQueueDAO.java` 与 `InMemoryWorkflowMessageQueueDAO.java`，配合 #1884/#1772 的 unack 租约——正是断线重投的底层原语。
  - 多语言 SDK：`conductor-clients/`；Agent 相关：`ai/`、`agentspan/`（近期 hosted agent runtimes 与 tool forwarding）。
- **可复用做法**：用 `correlationId` 作为跨设备任务编号；用 `idempotencyKey` 防重复副作用；用 `retryCount + workerId + outputData` 组成回执证据链；用 `WorkflowStatusListener` 明确「送达」与「执行完成」两个不同事件；用 unack 租约实现「接单后掉线，重连只执行一次」。

## 4. 趋势信号判定

Durable execution 引擎正在吸收 Agent 工作流：审批、tool calls、长任务、人机协同都被建模为工作流任务，**事件历史成为审计与回执的通用底座**。标签：`long-horizon-agent`、`observability`。

## 5. 局限与适用边界

- **优点**：模块 3 与模块 2 都有原生原语（idempotencyKey/correlationId/pause/resume/task retry/workerId），比自研队列语义更完整；事件历史与多语言 SDK 可直接复用。
- **局限**：
  - Java/Spring 技术栈重，部署与调优成本高；302 个 open issues，队列/锁/历史清理仍有长尾缺陷（#1830、#588、#53）。
  - 引擎只保证「任务状态」可靠，**不直接提供「产物送达收件端」的签收语义**；需要你把 `outputData` 映射为回执，并用外部通道记录收件确认。
  - `pause` 拦截的是引擎侧重派，若 worker 已持有租约，仍需配合 unack/租约超时与幂等键才能防双执行。
- **该用**：需要跨设备/跨 worker 派单、断线重投、暂停恢复与可审计事件历史的长任务系统；需要把「执行完成」与「已送达」拆成两个事件。
- **别用**：单机简单定时任务（Dagu 更轻）；没有 Java/Spring 运维能力的小团队；需要开箱即用的「回执签收 UI」而不愿做领域建模。
