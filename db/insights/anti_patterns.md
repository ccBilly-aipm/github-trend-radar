# 真实高频痛点与反模式库（V2 · Verified Anti-Patterns & Failure Modes）

> **维护者**：Brain（Codex）｜**属性**：Public-Safe（不含个人业务隐私）
> **更新铁律**：只记录有真实 Issue/PR/故障复现依据的工程深坑；拒绝泛泛而谈的观点。

## 条目模板

```markdown
### ANTI-001 · <简短反模式/陷阱名称>
- **标签**：`tag-a` · `tag-b`
- **首次记录 / 最近验证**：YYYY-MM-DD / YYYY-MM-DD
- **证据来源**：`owner/repo`（具体高频 Issue 编号、评论数或故障现象）
- **常见错误假设**：为什么团队容易踩进这个坑。
- **真实失效表现**：上线/扩展后会发生什么具体故障或成本失控。
- **正确规避做法**：可落地的架构对策或选型排查清单。
```

---

## 已验证反模式清单

### ANTI-001 · 将实验代码的模型适配视为稳定接口

- **标签**：`multimodal-agent` · `agent-eval`
- **首次记录 / 最近验证**：2026-11-30 / 2026-11-30
- **证据来源**：`Tencent/SelfEvolvingAgent` 的 VScan 复现报告。[生成方法缺失 #1](https://github.com/Tencent/SelfEvolvingAgent/issues/1) · [模型类与检查点不匹配 #12](https://github.com/Tencent/SelfEvolvingAgent/issues/12) · [剪枝路径参数丢失 #15](https://github.com/Tencent/SelfEvolvingAgent/issues/15) · [张量分支跳过剪枝 #18](https://github.com/Tencent/SelfEvolvingAgent/issues/18)
- **常见错误假设**：默认示例跑通后，替换为相邻模型家族、检查点或张量形状也会走同一生成和剪枝路径。
- **真实失效表现**：报告包含 `generate` 方法缺失、`inputs_embeds` 到达前向函数时为空，以及输入形状触发另一分支、剪枝被跳过却仍返回有效输出。
- **正确规避做法**：锁定代码、依赖和模型检查点，发布精简的组合清单。以固定输入分别跑默认和开启剪枝两条路径，并断言输出、剪枝前后 token 数和未支持组合的失败原因。接口与依赖持续维护时再考虑运行时接入。

### ANTI-002 · 把队列租约和实例去重当作业务副作用去重

- **标签**：`long-horizon-agent` · `observability`
- **首次记录 / 最近验证**：2026-11-30 / 2026-11-30
- **证据来源**：`conductor-oss/conductor` 修正过早重投和 SQL 队列超时语义，`dapr/dapr` 文档说明 Activity 的投递保证。[领取时起算租约 #1772](https://github.com/conductor-oss/conductor/pull/1772) · [SQL 队列超时 #1884](https://github.com/conductor-oss/conductor/pull/1884) · [Dapr Activity 文档](https://docs.dapr.io/developing-applications/building-blocks/workflow/workflow-features-concepts/#workflow-activities)
- **常见错误假设**：启动命令带幂等键、引擎有租约，外部写入就只有一次。
- **真实失效表现**：旧的 Conductor 队列可在第一执行端确认前过早投给第二端。Dapr Activity 明确采用至少一次，并可在重启或重试后再次调用工作方法。
- **正确规避做法**：把稳定的业务幂等键带到副作用提交端，重复尝试返回原结果，并记录尝试 ID。回归同时覆盖外部写入后、本地提交前的断线，以及暂停时仍在途的领取。

### ANTI-003 · 用归档时间戳判断每个产物可用

- **标签**：`local-memory` · `observability`
- **首次记录 / 最近验证**：2026-11-30 / 2026-11-30
- **证据来源**：ArchiveBox 曾有迁移后封存条目缺产物的报告，Linkwarden 的 worker 会在异常后的收尾更新留存时间。 [迁移 Issue 1935](https://github.com/ArchiveBox/ArchiveBox/issues/1935)、[处理收尾](https://github.com/linkwarden/linkwarden/blob/24adcc146ba356632859a1e8adb4bffae2874d11/apps/worker/lib/archiveHandler.ts#L202-L227)
- **常见错误假设**：作业有完成时间，即可认为正文和附件都能回读。
- **真实失效表现**：条目可打开但指定产物缺失，后续调度跳过了还需要补跑的步骤。
- **正确规避做法**：以产物清单核对成功状态、文件可读性和摘要。补跑时只选择失败步骤，重试和迁移都要抽验产物。对队列租约和副作用幂等分别应用 ANTI-002。

### ANTI-004 · 把候选优先级或历史余额当作准出授权

- **标签**：`security-guardrails` · `observability`
- **首次记录 / 最近验证**：2026-11-30 / 2026-11-30
- **证据来源**：Bifrost 将拒绝是否继续回退作为独立条件，Helicone 区分 BYOK/PTB 并支持乐观余额检查。 [回退条件](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/core/bifrost.go#L5871-L5903)、[尝试执行器](https://github.com/Helicone/helicone/blob/9254d10e5f11af76912f050e6198f274abc2f005/worker/src/lib/ai-gateway/AttemptExecutor.ts)
- **常见错误假设**：把免费候选排在首位，就不会在故障后使用收费凭据。
- **真实失效表现**：可用性策略可在更换提供方或同提供方换凭据时进入新的计费域。仅凭最后一次响应和异步账本难以确认前面的准出。
- **正确规避做法**：每次发送前核对目标计费域，未知状态封闭失败。付费必须拿到明确许可和预留结果，验收要求拒绝时付费发送桩的调用数为零。
