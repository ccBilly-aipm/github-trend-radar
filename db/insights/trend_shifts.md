# 跨仓范式拐点时间线（V4 · Paradigm Shifts）

> **维护者**：Brain（Codex）｜**属性**：Public-Safe（不含个人业务隐私）
> **准入门槛**：必须有 ≥ 2 个独立高活跃项目或高权重 Builder 集群（权重和 ≥ 6.0）共同印证的工程方向迁移。

## 条目模板

```markdown
### SHIFT-001 · <从旧范式 → 新范式>（YYYY-MM）
- **涉及标签**：`tag-a` · `tag-b`
- **印证项目 / 人物**：`owner/repo-a`、`owner/repo-b`；`@builder`
- **拐点观察**：生态实际投入从哪里迁移到了哪里（用合入 PR、版本变更和真实需求说话）。
- **FDE 行动含义**：未来做架构选型或设计个人工具链时应如何调整默认假设。
```

---

## 范式演进记录

### SHIFT-001 · 工作流运行历史补齐关联标签与重试事件（2026-11）

- **涉及标签**：`long-horizon-agent` · `observability`
- **印证项目 / 人物**：`dapr/dapr` 与 `dagucloud/dagu`。[Dapr #11261](https://github.com/dapr/dapr/pull/11261) · [Dagu #4308](https://github.com/dagucloud/dagu/pull/4308)
- **拐点观察**：两个独立引擎在同一周增强运行期证据。Dapr 在保存后把启动事件标签交给 event sink，使索引运行实例时可以直接使用这些标签。Dagu 在每次内联重试开始前持久化计数和 `retriedAt`，把原先要等终态才出现的信息提前给到运行界面。
- **FDE 行动含义**：选型时核对事件级关联标识、时间戳和落盘时机，再决定能否支撑尝试级对账。模型业务结果与独立收件端签收依旧需要应用定义契约。
- **证据边界**：两条主线合入记录支持上述工程方向，采用前仍要检查目标 release 和 SDK 是否包含对应实现。

### SHIFT-002 · 网页留存增加按产物去重与局部补跑（2026-11）

- **涉及标签**：`local-memory` · `document-parsing` · `observability`
- **印证项目 / 人物**：ArchiveBox 主线合入限定范围的封存产物去重。Linkwarden 稳定版本有按失败格式重置并继续保留成功格式的处理。 [ArchiveBox PR 1996](https://github.com/ArchiveBox/ArchiveBox/pull/1996)、[Linkwarden 格式重置](https://github.com/linkwarden/linkwarden/blob/24adcc146ba356632859a1e8adb4bffae2874d11/apps/web/pages/api/v1/worker/preservation.tsx#L128-L159)
- **拐点观察**：网页条目有多个独立生命周期的文件和正文派生物。归档记录的更新开始围绕产物和阶段展开，可单独评估复用与补跑。
- **FDE 行动含义**：把查看和收集界面与产物履历分开验收。需要依赖代码新功能时固定到目标版本，先测局部失败、重复收件和迁移回读。
- **证据边界**：封存文件去重、格式重置和业务级幂等分别成立，部署前需要以同一输入和接受端回执串联验证。

### SHIFT-003 · 网关开始按上游尝试归属授权与成本（2026-11）

- **涉及标签**：`security-guardrails` · `observability`
- **印证项目 / 人物**：Bifrost 的主线用回退和重试序号分隔记账。Helicone 的开源网关以授权方式描述候选，再接入预留和转发。 [Bifrost 归属](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/plugins/governance/main.go#L1237-L1261)、[Helicone 架构](https://github.com/Helicone/helicone/blob/9254d10e5f11af76912f050e6198f274abc2f005/worker/src/lib/ai-gateway/ARCHITECTURE.md)
- **拐点观察**：两个代码样本都把一次逻辑调用拆成可观察的上游尝试。提供方健康、凭据访问能力和支出许可各自影响同一尝试。
- **FDE 行动含义**：选型时分别查看路由、实际发送、预留和结算。以多凭据和流式中断的固定用例验证策略，现成遥测用于解释实际发生的调用。
- **证据边界**：这两个实现提供尝试级部件。拒绝后的实际调用数、同步预留和目标版本必须按本地策略验收。
