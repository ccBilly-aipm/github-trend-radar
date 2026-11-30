# anthropics/skills

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/anthropics/skills |
| 读取时间 | 2026-11-28 |
| 当前版本 / Commit | 无 Release（滚动提交）；HEAD `e4bb5d9` |
| Stars / Forks | 201,568 / 23,596 |
| 仓库形态 | `spec_and_skills`（豁免低代码占比惩罚，仍拒绝 awesome- 列表） |
| RepoScore | **80.9**（code 47.5 · builder 50.0 · demand 100 · momentum 100 · penalty 0；v1.1.0 校准：含 `anthropics` S 级官方组织保底权重 2.5x） |
| 标准化标签 | `agent-skills` · `tool-calling` · `document-parsing` |
| 数据口径 | Star/Fork/Open Issues 取 GitHub API；issues 新增、技术 Fork、Star 增速取 OpenDigger 2026-10 月度快照；活跃贡献者取近 30 天 commit 样本；代码占比取 git tree 快照。 |

## 1. 一句话定位

Anthropic 官方的 Agent Skills 规范与示例库：把「一个可重复的任务工作流」封装成 `SKILL.md` + 脚本/参考/资源目录，让 Claude 按需加载；同时开源了驱动 Claude 文档能力的 docx/pdf/pptx/xlsx 技能。

## 2. 反向需求拆解

- 201k star、23.6k fork、527 个 issue（含已关闭）说明需求早已超出「看示例」：大量个人与团队在自建技能，需要一份跨产品兼容基线。
- 高频 issue 暴露的真实痛点不是「模型不够聪明」，而是技能工程化缺位：
  - **命名空间与信任边界**：社区技能发布在 `anthropic/` 命名空间下，造成信任滥用（#492，46 评论）。
  - **触发可靠性**：官方 `run_eval.py` 出现 0% 触发率（#556，13 评论），并行 worker 还会串 skill UUID 造成假阴性（#1352）。
  - **上下文成本**：`claude-api` 技能一次注入约 156k tokens，单次工具调用就撑爆上下文（#1487）——技能不是越多越好，必须分片与延迟加载。
  - **分发治理**：`document-skills` 与 `example-skills` 安装出重复技能（#189）；组织级共享缺失（#228，17 评论）。
- 被满足的真实需求：把「团队 SOP + 脚本 + 模板 + 验收标准」变成可版本化、可复用、可评测的能力包，而不是每次重写超长提示词。

## 3. 关键架构 / 可复用做法

- **目录即能力单元**：`skill-name/SKILL.md` 必填 YAML frontmatter（`name` 与 `description`），可选 `license` / `compatibility` / `metadata` / `allowed-tools`；`name` 必须与父目录同名、仅小写字母数字和连字符、≤64 字符；`description` ≤1024 字符，要同时写清「做什么 + 何时用」。
- **渐进披露**：frontmatter 作为路由元数据，正文只在命中后加载；复杂能力拆到 `scripts/`、`references/`、`assets/`，避免一次注入全部内容。
- **三种分发形态**：Claude Code Plugin Marketplace（`/plugin marketplace add anthropics/skills`）、Claude.ai 付费计划内置、Claude API 上传自定义技能。
- **可复用做法**：技能描述按「检索触发词」设计；为技能建触发率回归集；把大技能拆小并在正文里延迟引用；为团队技能补版本号与 `compatibility` 字段。

## 4. 趋势信号判定

Agent Skills 正在成为跨 harness 的「能力分发层」：从 Claude Code 插件市场，到 MCP 暴露的 `server:skill`，再到 agentskills.io 独立规范。下一阶段竞争点会是技能市场、签名/权限与触发评测，而不是单条提示词技巧。标签：`agent-skills`、`tool-calling`、`document-parsing`。

## 5. 局限与适用边界

- 无 Release 版本线，滚动提交，难以锁定兼容版本；官方明确示例仅供演示，实际产品内行为可能不同。
- 无内置技能签名与权限模型，#492 这类命名空间信任问题需要平台侧治理。
- 触发质量高度依赖 `description` 文案；官方评测工具本身出现过 0% 触发与并行串扰。
- 本仓代码文件占比 17.6%，大量是 Markdown/模板；真正可复用的是具体技能的脚本与流程，而不是仓库本身作为「代码库」。
