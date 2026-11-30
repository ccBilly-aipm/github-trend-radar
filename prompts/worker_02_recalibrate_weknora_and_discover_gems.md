# 便宜模型接力提示词 — Worker 02：校准 weknora + 刷新巡检快照 + 挖掘大牛冷门仓

> **适用场景**：首批 16 个种子仓已全部入库，本任务负责用升级后的脚本做一次轻量收尾维护（不需要重读老仓），同时启动「以人找仓」发现 S/A 级大牛近期新开仓与共同 Star 冷门仓。

---

请你作为 `github-trend-radar` 项目的**维护与发现执行 Agent（Worker）**，工作目录为：`<PROJECT_ROOT>`。

### 第一步：刷新巡检快照与冷门潜力仓发现
在项目根目录依次运行：
```bash
python3 scripts/patrol_gatekeeper.py --patrol
python3 scripts/harvest_builders.py --discover-gems
```
- 确认 `memory/pending_tasks.json` 中 `openai/codex` 与 `openclaw/openclaw` 的误重读已自然清空；
- 查看 `memory/discovered_candidates.json` 中新发现的 S/A 级大牛新开仓与多人共同 Star 仓数量。

### 第二步：复核 `tencent/weknora` 的真实评分（修复旧口径伪影）
- `tencent/weknora` 此前因 OpenDigger 缺失被旧版脚本误扣 `-35` 分记为 `0.0 / skipped`。
- 请用本机 `gh` / GitHub API 拉取 `tencent/weknora` 近 30 天真实非 Bot 活跃贡献者数与有效 Issues/PR 数，按 `db/scoring_model.json` v1.1.0（已对 `opendigger_missing` 豁免高星低活误杀，并含 `tencent` A 级组织保底 `1.5x`）重算 `repo_score` 与 `score_breakdown`：
  - 同步更新 `db/repos_index.json`（含 `status`：达标 `≥ 65` 改为 `indexed`）与 `db/repos/tencent__weknora.md` 头部表格与口径说明。

### 第三步：刷新匹配队列、过硬门禁、更新看板与公开导出
依次运行：
```bash
python3 scripts/idea_radar.py --validate-ideas --match --build-missions --status
python3 scripts/patrol_gatekeeper.py --sync-signals --validate --strict --build-dashboard
python3 scripts/export_public_repo.py
```
- 确认 `--validate --strict` 输出 `[OK]` 且 `warnings=0`；
- 向 `memory/run_log.jsonl` 追加一行 `mode: "maintenance_and_gem_discovery"` 日志；
- 简短汇报：`tencent/weknora` 校准后得分、新发现的冷门潜力仓 Top 5、以及更新后的派单队列水位。
