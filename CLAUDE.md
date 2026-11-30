# CLAUDE.md

本仓库采用 **v2.0 四层自治治理架构**（规则架构师 Architect ↔ 常驻维护大脑 Codex ↔ 确定性引擎与定时调度 Scripts ↔ 便宜执行层 Flash），完整规范统一维护在 `AGENTS.md` 与 `docs/autonomous_governance_v2.md`。

## 启动必读
1. `python3 scripts/idea_radar.py --status`（查看当前全景水位）
2. `AGENTS.md` 与 `memory/run_log.jsonl`（最后 5 行）
3. 按角色直接读取已自动编译的固定动态提示词：
   - 便宜模型执行：`prompts/runtime/worker_next_run.md`
   - 高阶大脑维护：`prompts/runtime/brain_next_run.md`
   - 规则架构师回访：`prompts/runtime/architect_audit_packet.md`

## 完工统一收尾命令（自动过硬门禁、做生命周期扫描并重新编译下轮提示词）
- Worker 完成后：`python3 scripts/cycle_orchestrator.py --mode post-worker`
- Brain 维护/批准淘汰完成后：`python3 scripts/cycle_orchestrator.py --mode post-brain`
- 每日 0-Token 引擎巡检：`python3 scripts/cycle_orchestrator.py --mode daily-engine`
