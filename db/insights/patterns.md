# 可复用架构原语库（V1 · Architectural Patterns）

> **维护者**：Brain（Codex）｜**属性**：Public-Safe（不含个人业务隐私）
> **更新铁律**：同类机制必须合并更新而非重复新增；每条必须写清可验证证据、适用边界与工程代价。

## 条目模板

```markdown
### PAT-001 · <简短工程模式名称>
- **标签**：`tag-a` · `tag-b`
- **首次提炼 / 最近验证**：YYYY-MM-DD / YYYY-MM-DD
- **证据来源**：`owner/repo`（具体目录/PR/Issue/机制）
- **核心机制**：3~4 句讲清可脱离原仓直接复用的工程做法。
- **适用场景**：什么时候应该照搬这套模式。
- **工程代价与边界**：什么情况下不要硬套（性能/运维/复杂度成本）。
```

---

## 已提纯模式清单

### PAT-001 · 同事务登记投递意图与发件回执

- **标签**：`long-horizon-agent` · `observability`
- **首次提炼 / 最近验证**：2026-11-30 / 2026-11-30
- **证据来源**：`deepseek-ai/dsh-superagent-prototype` 的 `Engine` 单写者和 `Outbox.send` / `deliver`。[Engine 源码](https://github.com/deepseek-ai/dsh-superagent-prototype/blob/8c32a9dc5d72/src/core/engine.ts) · [Outbox 源码](https://github.com/deepseek-ai/dsh-superagent-prototype/blob/8c32a9dc5d72/src/app/outbox.ts#L22-L56)
- **核心机制**：为每次业务交付分配稳定消息 ID，把 `pending` 发件回执和异步投递任务写入同一事务。提交后由独立执行器取件发送。原型按消息 ID 去重，对同一工作项和会话控制投递顺序，并区分已发、目标消失与暂时不可投递。
- **适用场景**：工作流经聊天、Webhook 或其他跨进程通道回传产物，且需要在进程中断后续投。
- **工程代价与边界**：外部发送成功到本地标记 `sent` 之间仍有中断窗口。通道支持幂等时沿用同一 key，否则将未知结果保留为待核对。收件端签收单独建模，且需要为待重试记录设置保留期。

### PAT-002 · 本地 Agent HTTP 服务分层约束访问

- **标签**：`computer-use` · `security-guardrails`
- **首次提炼 / 最近验证**：2026-11-30 / 2026-11-30
- **证据来源**：`bytedance/UI-TARS-desktop` 的 Agent Server 硬化。[绑定地址与令牌 #2026](https://github.com/bytedance/UI-TARS-desktop/pull/2026) · [Host 校验 #1975](https://github.com/bytedance/UI-TARS-desktop/pull/1975) · [Origin 拒绝语义 #2044](https://github.com/bytedance/UI-TARS-desktop/pull/2044)
- **核心机制**：默认绑定 loopback。允许非 loopback 绑定前要求配置访问令牌。服务端分别校验允许的 `Host` 和浏览器 `Origin`，并对不允许的来源返回稳定的 403。限制条件应在有副作用的路由执行前生效。
- **适用场景**：CLI 或桌面 Agent 暴露本机 HTTP 控制面，并允许在显式配置后交给可信设备访问。
- **工程代价与边界**：反向代理需要显式配置可信转发头和外部域名。令牌、主机名校验和来源校验各自承担一层保护。按设备和操作缩小访问权限仍由应用负责。

### PAT-003 · 用合成上游流回放各客户端协议契约

- **标签**：`tool-calling` · `agent-eval` · `observability`
- **首次提炼 / 最近验证**：2026-11-30 / 2026-11-30
- **证据来源**：`BerriAI/litellm` 的 provider 测试回放和断流后的用量处理，`Portkey-AI/gateway` 的流分块解析。[VCR 说明](https://github.com/BerriAI/litellm/blob/8e695e5/tests/VCR_TESTING.md) · [客户端离开后的上游 drain #54612](https://github.com/BerriAI/litellm/pull/54612) · [Portkey 的流处理](https://github.com/Portkey-AI/gateway/blob/669825c/src/handlers/streamHandler.ts)
- **核心机制**：固定合成上游应答、网络分块和终止位置。在每个客户端协议上分别断言文本、按工具调用索引拼装的参数、终止类型和错误分类。将下游断开、上游截断、上游正常结束建成独立样例，按请求关联原始事件与归一化结果。
- **适用场景**：同一网关服务多个协议或 SDK，且升级需要比对流生命周期。
- **工程代价与边界**：默认录制可随 TTL 刷新。发布门禁用版本化合成样例和隔离的 mock 上游，真实录制需脱敏，且单独核对上游取消和计量语义。

### PAT-004 · 分开记录原始快照、产物与步骤尝试

- **标签**：`document-parsing` · `local-memory` · `observability`
- **首次提炼 / 最近验证**：2026-11-30 / 2026-11-30
- **证据来源**：ArchiveBox 按插件重跑，Linkwarden 保留成功格式并重置失败格式。 [插件重跑](https://github.com/ArchiveBox/ArchiveBox/blob/3396d164ca5013547d5470b81eee72f76d05128b/archivebox/core/models.py#L4409-L4421)、[格式修复](https://github.com/linkwarden/linkwarden/blob/24adcc146ba356632859a1e8adb4bffae2874d11/apps/web/pages/api/v1/worker/preservation.tsx#L128-L159)
- **核心机制**：为原始输入保存来源、访问域与字节摘要，为产物保存版本、生成器和输出摘要，为每个处理步骤追加尝试记录。收件事件去重和内容合并分别做，同一份归档可保留多个来源。只重跑失败步骤，成功产物由同一归档 ID 和摘要引用。
- **适用场景**：正文和附件分开生成，同一原始输入会多次派生或从不同入口重投。
- **工程代价与边界**：解析和同步需要有各自的幂等键。请求地址、实际响应地址与页面 canonical 声明分别记录。允许从已有快照换提取器回放，解析器版本和跨任务去重缓存都要纳入可复现性检查。 [Readability 输出](https://github.com/mozilla/readability/blob/ab4027a8b37669745016869a37a504727992b2ba/Readability.js#L2747-L2804)、[Trafilatura 元数据](https://github.com/adbar/trafilatura/blob/f2345ea79039820140c667c5e842856544f9b011/trafilatura/metadata.py#L463-L490)

### PAT-005 · 在每次实际准出前授权并预留

- **标签**：`security-guardrails` · `observability`
- **首次提炼 / 最近验证**：2026-11-30 / 2026-11-30
- **证据来源**：Bifrost 按回退和重试序号归集用量，Helicone 表达授权方式并提供事务预留。 [Bifrost 尝试记账](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/plugins/governance/main.go#L1237-L1261)、[Helicone 候选对象](https://github.com/Helicone/helicone/blob/9254d10e5f11af76912f050e6198f274abc2f005/worker/src/lib/ai-gateway/types.ts)、[钱包预留](https://github.com/Helicone/helicone/blob/9254d10e5f11af76912f050e6198f274abc2f005/worker/src/lib/durable-objects/Wallet.ts#L455-L532)
- **核心机制**：在物理发送点绑定逻辑请求 ID、尝试 ID、授权域、额度池、凭据 ID、路由和价格版本。每次重试和回退重新检查实际候选。付费路径须有单独授权和原子预留回执，收到使用量后按尝试键幂等结算。
- **适用场景**：同一个模型别名可指向多个计费域，且请求链可以更换凭据或上游。
- **工程代价与边界**：冻结金额使用明确单位和上限。已知可撤销才释放预留，断流、超时或用量未知时保留待核状态。合成测试测量实际发送次数，用显式付费样例校验计数器。

### PAT-006 · 固定样例并独立采集触发与产物证据

- **标签**：`agent-skills` · `agent-eval` · `agent-sandbox`
- **首次提炼 / 最近验证**：2026-11-30 / 2026-11-30
- **证据来源**：SkillsBench 分开版本化任务和执行器，并用宿主专属轨迹解释触发。 [版本合约](https://github.com/benchflow-ai/skillsbench/blob/2adce5ab404c0820cb791486f27c44f09df4cfde/docs/dataset-versioning.md#L9-L62)、[宿主证据](https://github.com/benchflow-ai/skillsbench/blob/2adce5ab404c0820cb791486f27c44f09df4cfde/docs/harnesses/skill-invocation-surfaces.md#L71-L131)
- **核心机制**：固定输入、技能内容摘要、宿主和运行配置。用已知正确解先检查容器和 verifier，再用独立适配器记录每个宿主的触发证据，使用同一组断言检查产物。有 Skill 与无 Skill 分别统计。
- **适用场景**：同一技能在多个宿主复用，且需要识别安装、触发、执行与产物差异。
- **工程代价与边界**：验收基准需与被测端输出分隔。较弱的轨迹信号记录为推断或未知，对真实触发的结论绑定受测版本。
