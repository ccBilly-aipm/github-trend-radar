# maximhq/bifrost

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/maximhq/bifrost |
| 读取时间 | 2026-11-30（UTC） |
| 当前版本 / Commit | [`transports/v2.7.0`](https://github.com/maximhq/bifrost/releases/tag/transports/v2.7.0)（2026-11-27） · [`38e217088aad`](https://github.com/maximhq/bifrost/commit/38e217088aad3e87e8fee6b2f8ea2c666f0d037f)（`dev`，2026-11-30） |
| Stars / Forks | 10,122 / 1,674 |
| 仓库形态 | `code_runtime` |
| RepoScore | **61.0**（code 100 · builder 0 · demand 100 · momentum 55.1 · penalty 0） |
| 标准化标签 | `mcp-gateway` · `observability` · `security-guardrails` |
| 数据口径 | GitHub API：截至 2026-11-30 13:53 UTC 往前 30 天，默认分支 786 提交、非 Bot 可识别作者 48、非 Bot 新开 Issue 175 / PR 1031。Git tree 7100 文件，非文档 76.5%、源码扩展名 63.6%。OpenDigger 2026-10 技术 Fork 190。OpenDigger 2026-10 新 Star 765，按模型折算 14 天 357。 |

> 通用巡检路由 `skipped`。定向评估已核对权限与逐次付费边界，保留可复用机制及约束。

## 1. 一句话定位

Bifrost 是 Go 编写的模型与 MCP 网关，提供虚拟密钥、按上游与模型的访问策略、自动回退、调用遥测和使用量记录。

## 2. 反向需求拆解

- 自定义上游的协议转换曾漏掉多模态工具结果。定价表中的供应方 ID 写法不一致也曾使已知模型显示零成本。网关的协议成功和估算价格都需要独立核对。 [Issue 9456（5 条评论）](https://github.com/maximhq/bifrost/issues/9456)、[Issue 9786（4 条评论）](https://github.com/maximhq/bifrost/issues/9786)
- 主线加入 relay 凭据由受控配置管理的修复，并补充放弃请求的追踪时间。值班有必要区分哪个提供方实际服务，以及上游尝试何时失去下游订阅。 [PR 10494](https://github.com/maximhq/bifrost/pull/10494)、[PR 10621](https://github.com/maximhq/bifrost/pull/10621)

## 3. 关键架构 / 可复用做法

- 主路和跨提供方回退分别进入 `tryRequest` 或 `tryStreamRequest`，各自运行 `RunLLMPreHooks`。治理检查先判访问，再判断负担限额，已知超额返回 402。拒绝结果若未设置 `AllowFallbacks=false`，核心允许进入显式的后续候选，治理插件的普通拒绝构造器没有设这个字段。 [core/bifrost.go](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/core/bifrost.go#L5871-L5903)、[治理评估](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/plugins/governance/main.go#L790-L810)、[拒绝构造器](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/plugins/governance/utils.go#L564-L574)
- 同提供方内的凭据选择与重试在核心循环中发生，调用 `requestHandler(currentKey)`，永久鉴权/配额类故障可使其继续轮换。该循环没有重跑前面的 LLM 治理钩子。已知预算的部署可沿用提供方级限制，免费和付费凭据混池时需要独立的逐次准出。 [核心重试循环](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/core/bifrost.go#L7412-L7462)、[调用点](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/core/bifrost.go#L7750-L7759)、[密钥轮换](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/core/bifrost.go#L7988-L8010)
- 本地治理存储会跳过无运行态的预算项。PostLLMHook 通过回退序号和重试序号归属用量，并在响应后后台更新。可复用尝试标识和限额归属，事前授权与预留还需要额外能力。 [预算状态查询](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/plugins/governance/store.go#L4144-L4156)、[尝试级记账](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/plugins/governance/main.go#L1237-L1261)
- 仓内回退回归用本地 HTTP 桩和计数器验证进入回退链的条件。显式禁止回退时断言两处上游均为 0，保持默认时断言回退服务 1 次。 [上游测试](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/core/streamfallback_test.go#L1962-L2018)

## 4. 趋势信号判定

兼容网关把路由、治理、回退和观察拆成独立环节，控制点需要区分请求、提供方和实际选中的凭据。标签为 `mcp-gateway`、`observability`、`security-guardrails`。

## 5. 局限与适用边界

可借鉴虚拟密钥、路由追踪、尝试序号及回退测试。费用隔离需将预算未知、已耗尽及鉴权失败作为独立拒绝条件，在每次实际准出前绑定身份、凭据和价格版本，并将拒绝从可用性回退中隔离。开源默认配置不能单独签发“免费耗尽后付费调用为 0”的保证。

[本次固定版本的 README](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/README.md)
