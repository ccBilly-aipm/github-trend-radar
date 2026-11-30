# GitHub Trend Radar v2.0 — 规则架构师定期回访体检报告包（Architect Audit Packet）

> **自动生成时间**：`{{GENERATED_AT}}`
> **适用角色**：Layer 0 规则架构师（Pro 级强模型定期回访巡检，配套 `skills/07_architect_system_audit.md`）

---

## 1. 系统运行遥测与本机健康度快照
{{TELEMETRY_SUMMARY}}

- **当前 Brain 唤醒标志**：`{{BRAIN_TRIGGERS}}`
- **已立碑淘汰原因分布**：`{{TOMBSTONE_STATS}}`

## 2. 留存分最低 / 待处置仓库清单（Top 8）
{{LOWEST_RETENTION_REPOS}}

## 3. 当前研究延伸分支状态（检查是否发散、死循环或停滞）
```json
{{EXTENSION_BRANCHES_JSON}}
```

## 4. 给规则架构师的 6 项回访核查任务
请基于上述遥测并抽检最近新建的 `db/repos/*.md`、`db/insights/*.md`、`db/tombstones.json` 与 `memory/run_log.jsonl`：
1. **防刷榜评分与口径校准**：检查 `db/scoring_model.json` 是否出现新误杀或放水；
2. **价值提纯与淘汰效率**：检查 `db/insights/` 信噪比是否足够高、`db/repos/` 是否被有效控制在上限以内；
3. **动态提示词演化质量**：检查 `prompts/runtime/worker_next_run.md` 与 `extension_branches` 是否有效延伸且无跑偏；
4. **硬门禁查漏补缺**：把近期 Worker/Brain 反复踩到的坑固化进 `scripts/patrol_gatekeeper.py` 或 `scripts/lifecycle_manager.py`；
5. **本机防膨胀核查**：检查是否出现新的大体积缓存、日志或冗余 Prompt 文件；
6. **迭代规则版本号**：落地修改后递增 `db/lifecycle_policy.json` / `db/scoring_model.json` 版本号并验证全链路 `[OK]`。
