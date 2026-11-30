# ggml-org/llama.cpp

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/ggml-org/llama.cpp |
| 读取时间 | 2026-11-28 |
| 当前版本 / Commit | 最新稳定 `v1.1.0`；nightly build `b12823`（2026-11-28）；HEAD `8e23278` |
| Stars / Forks | 136,465 / 26,193 |
| 仓库形态 | `code_runtime`（无 data flag；发布以 `b####` 每日构建 + 少量稳定版） |
| RepoScore | **88.7**（code 100 · builder 100 · demand 79.5 · momentum 69.3 · penalty 0） |
| 标准化标签 | `local-inference` · `quantization` |
| 数据口径 | Star/Fork/Open Issues 取 GitHub API 快照；issues 新增、技术 Fork、Star 增速取 OpenDigger 2026-10 月度快照；贡献者取近 50 条 commit（`allozaur` 9、`am17an` 6、`0cc4m` 4 等分散）；代码占比取 git tree；builder 分 = `ggerganov`(S 3.0) + `ngxson`(A 1.5) + 3 位 B 级（各 0.8）权重和 6.9 × 20，封顶 100。 |

## 1. 一句话定位

C/C++ 的 LLM 推理引擎 + GGUF 生态核心：用 ggml 在 CPU/GPU/各种加速后端上跑量化模型，并提供 OpenAI 兼容的 `llama serve`，是本地/端侧推理的事实标准（v1.0.0 已发布）。

## 2. 反向需求拆解

- 高讨论 issue 全部围绕**新模型/新格式的第一时间支持与后端正确性**：
  - #23577（36 评论，open）Qwen3.6 27B 的 MTP 在长会话后输出重复 `////`；
  - #27330（15 评论）CUDA graphs 在 RTX 5090 Laptop / sm_120 上挂起 GPU 通道（RC watchdog + Xid 8）；
  - #29058（9 评论）要求支持 Ternary-Bons 的 Prism `PQ2_0`（GGML type 142）与 `PTQ1_0`（type 143）新量化类型；
  - #32918（8 评论）`convert_hf_to_gguf.py` 对 Qwen 3.8 27B 报张量数量错误；
  - #31828（6 评论）Vulkan 在 Intel Arc B 系列长上下文/RAG prompt 下输出损坏；
  - #31220（5 评论）投机解码性能回退；#29466（6 评论）`--split-mode tensor` 第二次请求触发 `GGML_ASSERT`；
  - 历史：`#1602` Falcon 支持（210 评论）是「新架构催更」的原型。
- 合入侧证据（2026-11-27~28 当天）：#33062 Inkling 2 的 nvfp4 pass-through；#33162 修复 CUDA ADD_ID 在 token 数超过 65535 时的 launch；#33106 Vulkan 空 conv3d kernel 校验；#32860 Vulkan coopmat2 GDN 进一步优化；`ggml: support quant scales for fp8 and nvfp4`（per-tensor/per-channel/per-expert）进入构建。
- 真实需求：**新模型架构/量化格式 day-0 支持、各后端数值一致、长上下文与投机解码稳定、消费级硬件可用**。

## 3. 关键架构 / 可复用做法

- **ggml + llama.cpp 分层**：`ggml/` 提供张量库与后端抽象，`llama.cpp` 负责模型图、KV cache、采样与 API；`gguf-py/`、`conversion/`、`convert_hf_to_gguf.py` 构成 HF → GGUF 转换链路；`common/`、`examples/`、`app/`（UI）、`benches/`、`ci/`。
- **多后端矩阵**：CUDA、Metal、Vulkan、SYCL、HIP/ROCm、Hexagon 等（issue 中可见 RTX 5090、Intel Arc、Snapdragon Hexagon、gfx1200 等真实设备案例）；后端实现差异是 bug 的主要来源。
- **发布工程**：每日 `b####` 构建（`b12823`，2026-11-28）+ 稳定 tag（`v1.1.0`）；README 直接给出 `llama serve -hf ggml-org/Qwen3.5-0.8B-GGUF` 的一行式 OpenAI 兼容服务；`docs/ops.md` 记录算子支持。
- **量化格式前沿**：fp8/nvfp4 的 per-tensor/per-channel/per-expert-per-channel scale、ternary（PQ2_0/PTQ1_0）类型、Inkling 2 pass-through——量化已从「降到 4bit」进化为「按硬件/模型结构定制数值格式」。
- **可复用做法**：后端抽象 + 单测/CI 分后端跑；GGUF 作为分发容器；convert 脚本与模型架构同步更新；每日构建降低发布成本；用 `llama serve` 提供 OpenAI 兼容面，承接上层 Agent。

## 4. 趋势信号判定

本地推理层仍是 AI 基础设施中最快吸收新模型的一层：新架构、新量化格式在数天内进入 nightly；竞争焦点从「能跑」转向「后端一致性、长上下文稳定性、量化数值效率」。标签：`local-inference`、`quantization`。

## 5. 局限与适用边界

- **不是训练/大规模服务平台**：面向单机/端侧推理；高吞吐多租户服务应选 vLLM/SGLang 等。
- **后端质量不均**：CUDA 之外（Vulkan/ROCm/SYCL/Hexagon）问题更多；同一模型在不同后端可能表现不同。
- **高频变更**：每日构建 + 活跃合入意味着版本间行为可能变化；生产应锁 build/tag 并回归关键模型。
- **构建复杂度**：CMake 选项与硬件组合多，打包/交叉编译成本高。
- **该用**：本地/端侧推理、Apple Silicon 与消费级 GPU、GGUF 转换与量化、给 Agent 提供本地 OpenAI 兼容端点。
- **别用**：训练、微调框架；需要多租户配额/计费/高可用集群的服务端；团队无 C++ 构建与硬件调试能力。
