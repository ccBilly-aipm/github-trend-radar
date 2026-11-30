# Skill 05: 高阶大脑审校、方案收口与下一轮决策（brain-synthesis）

> **执行主体**：高阶规划大脑（**Codex** 或 Pro 级强模型）——在便宜模型（Flash）完成一批仓库建卡或深挖后执行。

## 1. 触发条件
- 便宜模型执行完 `memory/worker_missions.json` 中的一批任务，并已通过 `patrol_gatekeeper.py --validate --strict`；
- 用户希望针对某个 `P0`/`P1` 想法锚点，把库里已有项目综合成「可直接上手的方案组合」；
- 定期复盘（每周）：审计便宜模型的卡片质量、校准 `scoring_model.json` / `taxonomy.json`、决定哪些仓库开启 `force_deep_read: true` 做源码级拆解。

## 2. 必须读取的输入
1. `memory/idea_matches.json`（0 Token 引擎算出的想法 × 项目库匹配与缺口报告）
2. `db/ideas/ideas_index.json` 与目标想法卡 `db/ideas/YYYYMMDD_<slug>.md`
3. 命中排名靠前的仓库摘要卡 `db/repos/<owner>__<repo>.md`
4. `memory/run_log.jsonl`（最近 5 条，了解便宜模型本轮干了什么、有无降级或异常）
5. `private/user_context.md`（结合用户当前工作与个人成长目标做取舍）

## 3. 执行步骤

### Step 1：抽检便宜模型产出质量（大脑把关）
快速审视本轮新入库或重读的 `db/repos/*.md`：
- 是否沦为泛泛而谈的科技新闻，缺少真实 Issue/PR 证据？
- 第 3 节「可复用做法」是否足够具体到模块/协议/机制？
- 第 5 节「什么场景该用 / 别用」是否清晰？
- 如发现系统性问题，直接补充约束到 `skills/03_demand_reverse_engineer.md` 或 `scripts/patrol_gatekeeper.py`。

### Step 2：面向想法锚点输出 FDE 级方案收口
针对每个活跃的 `P0`/`P1` 想法，结合用户的真实场景输出四项结论：
1. **推荐组合方案（Architecture Composition）**：选哪 1～3 个开源项目组合，各自拿哪一块模块复用，为什么不选其他候选仓？
2. **明确差距与二次改造点（Gaps & Build vs Buy）**：哪些能力在开源生态里还缺位，必须自己写胶水层或二次开发？
3. **直接淘汰清单（Kill List）**：哪些高 Star 项目看似相关但不符合 `non_goals` / `acceptance_criteria`，直接划掉避免浪费时间。
4. **下一轮算力指令（Next Worker Actions）**：
   - 哪些高价值仓值得设 `force_deep_read: true`（让便宜模型去读核心源码目录）？
   - 哪些缺口模块需要调整英文检索词再做一轮 `--search-gaps`？
   - 哪些已验证完毕的想法可以标记为 `synthesized` 或 `archived`？

### Step 3：结构化回写并刷新看板
1. 将匹配对照表与最终判断回写至 `db/ideas/ideas_index.json`（更新 `matched_repos`、`brain_verdict`、`status`、`updated_at`）和对应的 `db/ideas/YYYYMMDD_<slug>.md` 第 3、4 节。
2. 如需给某些仓库开启源码深读，更新 `db/repos_index.json` 对应条目的 `force_deep_read: true`。
3. 运行确定性脚本校验并刷新本地看板：
   ```bash
   python3 scripts/idea_radar.py --validate-ideas --match --build-missions
   python3 scripts/patrol_gatekeeper.py --sync-signals --validate --strict --build-dashboard
   ```
4. 向 `memory/run_log.jsonl` 追加一行 `mode: "brain_synthesis"` 的记录。
