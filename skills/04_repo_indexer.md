# Skill 04: 目录库建卡与状态更新（repo-indexer）

## 触发条件
完成 `skills/03_demand_reverse_engineer.md` 分析后立即执行。

## 执行步骤
1. **生成/更新摘要卡**：在 `db/repos/` 下写入 `<owner>__<repo>.md`，文件头表格必须包含：项目链接、读取时间、当前版本/Commit SHA、Stars/Forks、`repo_type`、RepoScore（与 `score_breakdown` 明细，必须与 JSON 完全一致）、标准化标签与数据口径。
2. **更新项目索引**：严格按 `db/repos_index.json` 的 `_schema` 更新该仓库的记录（含 `repo_type`、`data_flags`、`snapshot`、`score_breakdown`、`repo_score`、`tags`、`one_liner`、`associated_builders`），若为 `on-demand` 触发则重置 `force_deep_read: false`。
3. **回写研究前沿增量（`memory/research_frontier.json`）**：
   - 将本轮深读的仓库追加到 `recently_researched` 顶部（含 `full_name`、`read_at`、`score`、`tags`、`takeaway`、`source_mission`）；
   - 若发现了高信噪比共性机制或反常识痛点，追加到 `key_discoveries`（`distilled: false`）；
   - 若有值得继续延伸的明确子问题/竞品检索线索，追加到 `extension_branches`（**必须设置 `"status": "proposed"`，禁止 Worker 擅自标为 `approved`**）。
4. **统一收尾门禁、看板刷新与下轮提示词编译**：运行总控脚本（自动执行 `--sync-signals`、`--validate --strict`、`--build-dashboard`、刷新想法匹配/派单、做生命周期体检并自动更新 `prompts/runtime/worker_next_run.md`）：
   ```bash
   python3 scripts/cycle_orchestrator.py --mode post-worker --repos-done <本轮深读仓数>
   ```
   **若 `--validate --strict` 返回非 0 退出码（非法标签、分数算术不一致、缺章节、或疑似跨仓 Issue 串扰），必须修复并重跑直到 `[OK]`（连续失败 2 次将触发自动熔断）。**
5. **追加运行日志**：向 `memory/run_log.jsonl` 追加一行 JSON，记录时间、模式（`worker_mission_batch`）、扫描数、深读数、跳过数、`patrol_status` 与新发现趋势簇（权重和 ≥ `6.0`）。
