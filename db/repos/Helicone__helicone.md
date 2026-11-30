# Helicone/helicone

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/Helicone/helicone |
| 读取时间 | 2026-11-30（UTC） |
| 当前版本 / Commit | [`v2025.08.21-1`](https://github.com/Helicone/helicone/releases/tag/v2025.08.21-1)（2025-08-21） · [`9254d10e5f11`](https://github.com/Helicone/helicone/commit/9254d10e5f11af76912f050e6198f274abc2f005)（`main`，2026-11-17） |
| Stars / Forks | 6,296 / 712 |
| 仓库形态 | `code_runtime`（stale_releases, low_recent_activity） |
| RepoScore | **30.2**（code 46.8 · builder 0 · demand 48.1 · momentum 32.2 · penalty 0） |
| 标准化标签 | `observability` · `security-guardrails` |
| 数据口径 | GitHub API：截至 2026-11-30 13:56 UTC 往前 30 天，默认分支 4 提交、非 Bot 可识别作者 1、非 Bot 新开 Issue 8 / PR 25。Git tree 4750 文件，非文档 86.9%、源码扩展名 53.5%。OpenDigger 2026-10 技术 Fork 23。OpenDigger 2026-10 新 Star 65，按模型折算 14 天 30。 |

> 通用巡检路由 `skipped`。定向收录可复用的尝试记录与预留接口，维护活跃度和发布落差按原口径保留。

## 1. 一句话定位

LLM 请求日志与成本观测平台。开源 Worker 网关把调用展开为自带密钥（BYOK）与平台余额付费（PTB）的候选尝试，再由执行器转发并归集结果。

## 2. 反向需求拆解

- 上游维护记录反映模型成本表、无数据提示和接入文档需要持续跟进。费率应记录版本和单位，未知成本应显式呈现。 [Issue 5869](https://github.com/Helicone/helicone/issues/5869)、[PR 5878（7 条评论，已合入）](https://github.com/Helicone/helicone/pull/5878)
- 主线近 30 天有 4 次提交。所有权公告已变更，GitHub 最新 Release 仍为 2025 年 8 月版本。需以固定提交区分源代码中的网关路径和旧发布包。 [所有权公告 PR 5871](https://github.com/Helicone/helicone/pull/5871)

## 3. 关键架构 / 可复用做法

- `AttemptBuilder` 分别构造 BYOK 与 PTB，模型顺序内优先尝试 BYOK。`SimpleAIGateway` 逐次把实际候选和授权方式交给执行器。仓内回归明确期望在启用平台付费并获得额度时，BYOK 鉴权失败可以进入 PTB。这个默认行为适合可用性策略。 [候选生成](https://github.com/Helicone/helicone/blob/9254d10e5f11af76912f050e6198f274abc2f005/worker/src/lib/ai-gateway/AttemptBuilder.ts#L39-L88)、[调度循环](https://github.com/Helicone/helicone/blob/9254d10e5f11af76912f050e6198f274abc2f005/worker/src/lib/ai-gateway/SimpleAIGateway.ts#L242-L326)、[上游回归](https://github.com/Helicone/helicone/blob/9254d10e5f11af76912f050e6198f274abc2f005/worker/test/ai-gateway/byok-ptb-priority.spec.ts#L91-L128)
- `AttemptExecutor` 将选中的尝试与余额策略关联，钱包以事务为预留记账。主线同时存在基于已缓存余额的乐观转发路径。业务要求先拿到预留回执才准出时，需要改造该边界。 [尝试执行器](https://github.com/Helicone/helicone/blob/9254d10e5f11af76912f050e6198f274abc2f005/worker/src/lib/ai-gateway/AttemptExecutor.ts)、[钱包预留](https://github.com/Helicone/helicone/blob/9254d10e5f11af76912f050e6198f274abc2f005/worker/src/lib/durable-objects/Wallet.ts#L455-L532)
- 可移植的设计是显式 `authType`、单一尝试执行对象和预留/结算/撤销日志。每次新尝试都要按实际凭据与预算类型记录准出判定。在阻断类用例里，用付费发送桩的调用数作为验收事实。

## 4. 趋势信号判定

成本跟踪开始在发送前介入候选选择，在发送后归属实际尝试。预留策略和端到端可观察性是两个可独立验证的组件。标签为 `observability`、`security-guardrails`。

## 5. 局限与适用边界

适合作尝试模型、钱包预留及遥测的设计参考。自托管文档主要承诺观测能力，完整网关还依赖 Worker、Durable Object 与余额服务。逐次费用隔离应采用显式许可、同步预留和跨计费域候选过滤，BYOK 优先级和乐观余额不足以承担这一承诺。

[本次固定版本的 README](https://github.com/Helicone/helicone/blob/9254d10e5f11af76912f050e6198f274abc2f005/README.md)
