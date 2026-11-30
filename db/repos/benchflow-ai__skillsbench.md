# benchflow-ai/skillsbench

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/benchflow-ai/skillsbench |
| 读取时间 | 2026-11-30（UTC） |
| 当前版本 / Commit | [`v1.1`](https://github.com/benchflow-ai/skillsbench/releases/tag/v1.1)（2026-06-14） · [`2adce5ab404c`](https://github.com/benchflow-ai/skillsbench/commit/2adce5ab404c0820cb791486f27c44f09df4cfde)（`main`，2026-11-24） |
| Stars / Forks | 1,940 / 383 |
| 仓库形态 | `spec_and_skills`（low_recent_activity） |
| RepoScore | **27.8**（code 39.9 · builder 0 · demand 46 · momentum 31.6 · penalty 0） |
| 标准化标签 | `agent-skills` · `agent-eval` · `agent-sandbox` |
| 数据口径 | GitHub API：截至 2026-11-30 13:58 UTC 往前 30 天，默认分支 2 提交、非 Bot 可识别作者 1、非 Bot 新开 Issue 5 / PR 27。Git tree 2877 文件，非文档 69.7%、源码扩展名 32.4%。OpenDigger 2026-10 技术 Fork 8。OpenDigger 2026-10 新 Star 60，按模型折算 14 天 28。 |

> 通用巡检路由 `skipped`。定向收录评测设计与样例结构，保留近 30 天主线维护口径和通用巡检原分。

## 1. 一句话定位

对 Agent 如何使用技能做对照评测的任务库。输入、技能、容器、已知解和产物验证分别落在可版本化的任务包中。

## 2. 反向需求拆解

- 一项任务的 verifier 缺少传递依赖固定，导致复跑可能在验证阶段中断。评测结果需要附带环境和 verifier 就绪状态。 [Issue 1090（1 条评论）](https://github.com/benchflow-ai/skillsbench/issues/1090)
- 仓库新归档了外部评测结果，按模型、运行模式与来源记录。结果表可以提供横向线索，跨宿主结论需要任务版本、模型版本和执行配置一致。 [PR 1094](https://github.com/benchflow-ai/skillsbench/pull/1094)、[PR 1093](https://github.com/benchflow-ai/skillsbench/pull/1093)

## 3. 关键架构 / 可复用做法

- 工作单元是 `task.md` 加 `environment/`、`oracle/`、`verifier/`。实际任务把装载样例的容器配置和执行超时写在 manifest，用独立验证脚本检查产物内部字段。 [任务 manifest](https://github.com/benchflow-ai/skillsbench/blob/2adce5ab404c0820cb791486f27c44f09df4cfde/tasks/offer-letter-generator/task.md)、[容器配置](https://github.com/benchflow-ai/skillsbench/blob/2adce5ab404c0820cb791486f27c44f09df4cfde/tasks/offer-letter-generator/environment/Dockerfile)、[产物断言](https://github.com/benchflow-ai/skillsbench/blob/2adce5ab404c0820cb791486f27c44f09df4cfde/tasks/offer-letter-generator/verifier/test_outputs.py)
- 数据集版本固定任务清单、提交和每个任务内容摘要，执行器版本单独记录。可以先用 Oracle 验证环境和验收样例，再记录有 Skill 与无 Skill 两组重复运行结果。 [版本约定](https://github.com/benchflow-ai/skillsbench/blob/2adce5ab404c0820cb791486f27c44f09df4cfde/docs/dataset-versioning.md#L9-L62)
- 仓内审计把 Claude Code/OpenCode 的工具调用与 Codex 的注入式轨迹区分开。适合为跨宿主平台各写一个触发适配器，独立收集可观察事件并用同一套 verifier 评价产物。宿主事件取证仍需锁定在实际受测版本。 [宿主触发证据](https://github.com/benchflow-ai/skillsbench/blob/2adce5ab404c0820cb791486f27c44f09df4cfde/docs/harnesses/skill-invocation-surfaces.md#L71-L131)

## 4. 趋势信号判定

技能评测可以把提示词看起来是否正确的问题拆成环境可复现、触发有证据、产物能验收三个独立结果。标签为 `agent-skills`、`agent-eval`、`agent-sandbox`。

## 5. 局限与适用边界

适合复用任务包、oracle 和盲测 verifier 结构。单测产物与真实宿主触发是两层检查，运行双方对照仍需锁定模型、宿主、配置、样本和网络策略。全套基准依赖外部运行器和容器，项目级小样例可以独立设计和本地执行。

[本次固定版本的 README](https://github.com/benchflow-ai/skillsbench/blob/2adce5ab404c0820cb791486f27c44f09df4cfde/README.md)
