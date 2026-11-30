# Skill 03: 需求反向拆解与趋势提炼（demand-reverse-engineer）

## 触发条件
当仓库通过 `skills/02_github_patrol.md` 准入闸门，或处于 `deep-mining` / `on-demand` 深读模式时执行。

## 分析输入（按优先级读取，控制上下文长度）
1. `README.md` 与核心目录树结构（判断架构形态与 `repo_type`）。
2. 近 30 天高频讨论的 Top 10 Issues（若仓库关闭 Issue Tracker，改读 Discussions / 核心 PR / 插件生态，并显式标记 `issues_disabled`）。
3. 近期合入的核心 PR / Release Notes（判断维护团队真正在投入什么底层能力）。
4. （仅 `deep-mining` 或 `on-demand` 模式）深入阅读核心源码目录。

## 必须产出的 5 个分析维度（禁止写成泛泛的科技新闻）
1. **一句话定位**：它到底在解决什么具体问题？属于哪种仓库形态（`code_runtime` / `spec_and_skills` / `release_hub`）？
2. **反向需求拆解**：大家为什么关注/催更它？结合具体高频 Issue/PR/Discussions 提炼背后被满足的真实需求与痛点。
3. **关键架构/可复用做法**：它怎么实现的？有哪些可以直接抽离复用的设计模式或模块？
4. **趋势信号判定**：它折射出什么 AI 演进趋势？严格从 `db/taxonomy.json` 的 `canonical_tags` 分配 **2～4 个**标准化英文能力标签。
5. **局限与适用边界（FDE 选型判定）**：明确写清短板（性能/安全/闭源依赖/运维成本），以及**什么场景该用它、什么场景不该用它**。

## 4 条硬质量门禁（违背任一条将被校验拦截）
1. **单仓隔离防串扰**：批量处理多个仓库时，必须逐个仓库独立拉取并核对 Issue/PR 编号与评论数；**严禁把 A 仓库的 Issue 编号、评论数或故障案例写进 B 仓库卡片**。
2. **标签必须有正文证据**：打出的每一个标准标签，都必须在卡片第 2 节或第 3 节中有明确的事实依据支撑；没有证据支撑的能力不得顺手贴标。
3. **禁止编造与口径透明**：无法获取的指标必须明确写清代理口径与异常标记（如 `issues_disabled`、`closed_source_core`、`bot_heavy_commits`），严禁凭空补数。
4. **确定性算分优先**：若 `memory/pending_tasks.json` 已给出脚本算分结果，必须直接沿用或严格按 `db/scoring_model.json` 公式复核，禁止自创归一化口径。
5. **只读越权红线（v2.0 写所有权）**：Worker 严禁修改 `db/ideas/`、`db/insights/`、`db/tombstones.json`、`db/scoring_model.json`、`db/taxonomy.json`、`db/lifecycle_policy.json`。

## 6. 增量发现与延伸线索回传（驱动下轮动态提示词演化）
每读完一个仓库，额外提炼两条结构化增量信号（在 `skills/04` 落盘时写入 `memory/research_frontier.json`）：
1. **关键发现（`key_discoveries`，仅在有真料时写）**：是否发现了可跨仓复用的架构原语、高频反常识痛点、或与近期已读仓形成印证的范式变化？没有硬货就不写，严禁凑数。
2. **建议延伸线索（`extension_branches`，状态必须为 `"proposed"`）**：若从该仓的 Issue/PR/依赖中发现一个高度相关的子问题或强竞品仓值得下轮继续深挖，写清 `parent_idea_id`、`question`、`search_queries` 与 `depth`（≤ 2），提交给 Brain 审批；若该方向已无新架构增量，诚实递增该分支的 `zero_gain_streak` 触发自动收敛。
