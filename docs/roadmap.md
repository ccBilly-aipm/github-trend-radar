# GitHub Trend Radar — 优先级演进路线图（v2.0 四层自治演化 + 公私双轨）

## Phase 1：MVP 冷启动与 16 标杆种子库（已完成）
- [x] **底座与防刷榜规则搭建**：目录结构、`scoring_model.json` v1.1.0、28 个受控标签词典、16 个标杆种子仓 + 5 位 S 级人物。
- [x] **GitHub CLI 鉴权打通 & 以仓找人扩库**：自动复用 `gh` 登录，人物库扩充至 74 位核心贡献者（S 5 / A 12 / B 57）。
- [x] **16 个种子仓全部首轮扫描建卡**：已完成 11 个 `indexed` + 4 个 `skipped` + 1 个 `archived`，点亮 10 个新兴趋势簇。
- [x] **首轮口径收尾（本轮完成）**：
  - [x] 校准 `tencent/weknora` 的 OpenDigger 缺失 0 分伪影（demand 分已恢复 100，总分 88.3）；
  - [x] 用回填后的 `associated_builders` 统一复核并落地首批 5 个 S 级仓（`anthropics/skills`、`anthropics/claude-code`、`openai/codex`、`deepseek-ai/deepseek-harness`、`openclaw/openclaw`）的 `builder` 分数口径；
  - [ ] 冷门潜力仓池仍待点亮：`harvest_builders.py --discover-gems` 已执行 2 轮，当前新开仓 0。

## Phase 2 高阶大脑接入与需求驱动闭环（已完成）

- [x] **三层协同框架与想法匹配引擎**由 `scripts/idea_radar.py` 提供，公开与本地匹配数据分开生成。
- [x] **完成首次想法导入**，录入 2 条 P0、2 条 P1 和 1 条 P2。首轮扩搜产出 30 条想法缺口派单。
- [x] **跑通动态派单、分批深读与 Brain 收口**。首批 2 条 P0 已有组合方案和 Kill List。本轮 8 条任务分两批，新增 7 张定向卡，复核跳过 1 仓，两批严格门禁均通过。2 条 P1 方案收口，保留固定来源与合成验收证据。

## Phase 3 自治演化、动态提示词与本机调度
- [x] **四层治理宪法与价值提纯规则**：`docs/autonomous_governance_v2.md`、`db/lifecycle_policy.json`、`db/tombstones.json`、`db/insights/` 提纯知识层、`private/decisions_ledger.md`。
- [x] **全生命周期管理与垃圾回收引擎**：`scripts/lifecycle_manager.py`（留存分计算、提纯前删除硬门禁、B 级人物剪枝、日志滚动压缩、`etag_cache` 7.4MB 瘦身修复）。
- [x] **研究前沿状态机与动态提示词编译器**：`memory/research_frontier.json` + `scripts/prompt_compiler.py`（自动编译固定路径 `prompts/runtime/worker_next_run.md` / `brain_next_run.md` / `architect_audit_packet.md`）。
- [x] **总控编排器与定时巡检模板**：`scripts/cycle_orchestrator.py`（文件锁 + 原子写 + 熔断 + 全库非种子仓巡检修复 + 墓碑 0-Token 过滤）+ `ops/launchd/` macOS 定时任务模板。
- [x] **常驻维护与架构师回访 SOP**：`skills/06_brain_maintenance_and_gc.md`、`skills/07_architect_system_audit.md`。
- [x] **运行态瘦身与首批淘汰闭环**。首次将 ETag 缓存从约 7.4 MB 减至 32 KB，3 张旧卡提纯立碑后移入废纸篓。本轮另有 1 仓确认跳过并立碑，其临时索引已通过审批流程移除。
- [x] **退役 4 份一次性 Prompt**。旧文件已移入废纸篓，生命周期报告的退役 Prompt 清单为空。
- [x] **完成 V1～V4 提纯和延伸分支收口**。本轮新增 3 条模式、2 条反模式、2 条跨仓观察和 2 条本地选型决策。延伸分支的结论在预算用完后可继续查阅。
- [x] **本机 `launchd` 管理脚本与多 CLI Worker Runner**：`ops/launchd/manage_launchd.sh`（dry-run / install / uninstall / status，含 `plutil -lint` 校验与 Worker 唤起参数）与 `scripts/worker_runner.py`（traecli / codex / claude / generic 适配、预检拦截、熔断、每日上限）。
- [x] **安装本机 macOS `launchd` 形态 A**。2026-11-30 确认 LaunchAgent 已加载，计划每天 09:15 运行纯 0-Token 引擎。
- [x] **验收形态 A 首次实跑**。2026-11-30 23:44（北京时间）完成联网巡检，25 个仓库检查成功，失败 0，严格门禁通过，Worker 队列为 0。`launchctl` 记录退出码为 0。
- [ ] **按需启用形态 B**。启用后引擎可按配置自动启动 Worker。
- [ ] **首次架构师回访体检**。运行约 15～20 仓或持续 1～2 周后用架构师体检包复核规则。

## Phase 4 看板、公私双轨与开源就绪

- [x] **看板 v2 视图升级**：`dashboard/index.html` 已接入「知识提纯库 (`db/insights`)」「研究前沿延伸树」「资产健康度与容量水位」面板，公开/私有数据契约通过端到端静态校验。
- [x] **本地 Git 与 pre-commit 护栏已就绪**。初始化 Git，配置忽略研发规格与本地运行态，安装可执行的隐私检查 hook。严格审计为 0 FAIL / 0 WARN，逐文件核验未跟踪列表无私有文件。
- [x] **公开导出与 CI/Pages 配置通过本地验收**。`llms.txt` 和 `public_trends.json` 包含提纯知识索引。仅含公开文件的临时快照通过单测、数据库严格校验及隐私审计。
- [ ] **首次发布至 GitHub**。确认公开范围和敏感词清单后再提交、推送，并观察远端 CI 与 Pages 的首次运行。
