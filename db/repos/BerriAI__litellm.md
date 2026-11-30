# BerriAI/litellm

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/BerriAI/litellm |
| 读取时间 | 2026-11-28 |
| 当前版本 / Commit | 最新稳定 `v1.111.0`；另有 LTS `v1.108.20`（2026-11-27）与 `v1.109.5`；HEAD `8e695e5` |
| Stars / Forks | 64,049 / 13,636 |
| 仓库形态 | `code_runtime`（`license_noassertion`） |
| RepoScore | **61.2**（code 100 · builder 0 · demand 91.4 · momentum 66.5 · penalty 0） |
| 标准化标签 | `mcp-gateway` · `observability` · `tool-calling` |
| 数据口径 | Star/Fork/Open Issues 取 GitHub API 快照；OpenDigger 2026-10：participants 1646、issues 新增 722、技术 Fork 969、月新增 Star 2584（14 天折算 1206）；builder 0 分因未命中人物库且 BerriAI 不在 `org_tier_floors`；代码占比取 git tree；License API 返回 NOASSERTION。 |

> 入库口径：本轮任务类型为 `P0_idea_gap`（想法「多客户端模型网关协议回归」），按 mission 要求纳入 `indexed` 供 `idea_radar --match` 复算；RepoScore 61.2 低于通用 65 阈值，仅作质量参考，不代表日常必读推荐。

## 1. 一句话定位

OpenAI/Anthropic 兼容的自托管 AI Gateway + Python SDK：用一套 OpenAI 格式统一 100+ LLM provider，代理 SSE streaming 与 tool calls，并叠加成本追踪、日志、guardrails、负载均衡与 MCP Gateway。

## 2. 反向需求拆解

- **供应链安全已成为首要信任问题**：#24512（487 评论）记录 1.82.8 中恶意 `litellm_init.pth` 窃取凭据；#24518（118 评论）完整复盘 PyPI 1.82.7/1.82.8 被污染；#47826（34 评论）又记录 1.107.0 的 `cook.pth` 事件。网关位于所有模型调用的必经路径，一旦被投毒影响面极大。
- **协议差异是日常故障源**：2026-11-28 合并的 PR 全部围绕跨 provider 语义——#54613 在 Vertex/Bedrock/Mantle 上原生提供 Claude；#54612 客户端离开后继续 drain Bedrock invoke stream（对齐 Python 行为）；#54611 无 API key 时解析 Bedrock/Vertex 凭据；#54610 修正 messages 到 Python 的翻译。说明「同一 OpenAI 请求在不同上游/客户端表现不一致」是持续痛点。
- 其他高讨论：#31263（33 评论，open）提出 Rust 迁移以压到亚毫秒开销；#12685（61 评论）长期运行内存偏高；#13419（51 评论）gpt-5 thinking 输出在 OpenWebUI 中缺失；#15230（39 评论）误报 Enterprise-only 限制。
- 真实需求：**同一请求在任意 provider/客户端下行为可断言**（流结束帧、tool-call 增量、错误映射、超时/断流），且网关自身可信、可观测、可回归。

## 3. 关键架构 / 可复用做法

**对想法「多客户端模型网关协议回归」的模块回答：**

- 命中模块：**流式响应与工具调用的契约回放**（must）。LiteLLM 已把「SSE 流处理 + tool-call 增量 + 上游断流」做成独立核心层，并提供 provider 级录制/回放测试设施。
- 可直接复用代码：
  - `litellm/litellm_core_utils/streaming_handler.py`：`TOOL_CALLS_ATTRIBUTE`、按 choice index 归并 `finish_reason`、`upstream_abort_error`、`upstream_non_openai_attributes`——流式 chunk 与 tool-call delta 的归一化核心。
  - `litellm/proxy/common_request_processing.py`：`STREAM_SSE_DATA_PREFIX`、SSE keepalive ping、`map_finish_reason`、`ChunkProcessor`、`settle_responses_stream_after_consumer_left`——结束帧与「客户端提前离开」的收尾逻辑。
  - `litellm/proxy/common_utils/responses_stream_errors.py`：SSE 断流错误的序列化口径。
  - 测试回放：`tests/VCR_TESTING.md`、`tests/_openai_record_replay_proxy.py`、`tests/capturing_transport.py`、`tests/_ws_vcr.py`、`tests/_vcr_conftest_common.py`、`tests/fixtures`——录制真实 provider 交互并离线回放，正是「同一组样例断言两种协议」的现成骨架。
- **按请求关联**：`litellm_call_id` 出现在 `litellm/proxy/dd_span_tagger.py`、`litellm/integrations/mlflow.py`、`litellm/integrations/supabase.py`、`litellm/types/embedding.py`，可作为客户端请求与上游日志/追踪的关联键（第三个模块「按请求关联客户端与上游错误」的候选实现）。
- **架构形态**：proxy 为 FastAPI 应用，provider 适配层按厂商拆分，router 负责重试/回退/负载均衡；MCP Gateway 与 MCP Bridge 在 README 中作为独立能力列出；发布线同时维护 LTS 与 dev/rc，说明兼容性压力大。

## 4. 趋势信号判定

AI Gateway 的竞争点已从「支持多少 provider」转向 **协议保真、流生命周期、供应链安全与可回归性**：谁能用同一组样例在不同客户端复现结束帧/错误类型，谁才能承接企业入口。标签：`mcp-gateway`、`observability`、`tool-calling`。

## 5. 局限与适用边界

- **优点/可直接复用**：流式与 tool-call 归一化集中、VCR 录制回放设施成熟、请求/调用 ID 可跨层关联；对本想法模块 2 属于**直接命中**，模块 3 可作候选。
- **局限**：
  - 体量与复杂度极高：5,618 个 open issues，单仓承载 100+ provider 适配，理解成本大。
  - **供应链历史风险**：三次凭据窃取/包污染事件（#24512 / #24518 / #47826）意味着生产使用必须锁 digest、验签、隔离密钥。
  - License 口径为 NOASSERTION，企业功能与开源边界需读原文确认；Rust 核心迁移（#31263）进行中，Python 代码路径未来可能迁移。
  - VCR fixture 含真实请求特征，复用前必须做敏感信息脱敏与版本对齐。
- **该用**：需要为一组合成样例断言 SSE 结束帧、tool-call 增量、上游断流错误的网关回归；需要现成的 provider 录制/回放骨架；需要 MCP Gateway 与成本/日志旁路。
- **别用**：只想接 1-2 个 provider 的轻量场景（直接用官方 SDK）；无法承担供应链审计与高频升级的团队；把 VCR 录制直接当生产回归而不脱敏。
