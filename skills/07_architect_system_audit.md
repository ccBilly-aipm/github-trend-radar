# Skill 07: 规则架构师定期回访巡检与规则迭代（architect-system-audit）

> **执行主体**：Layer 0 规则架构师（Pro 级强模型）
> **触发时机**：系统按 v2.0 规则自动运行一段时间（建议累计新跑 15～20 仓或每 1～2 周）后，由用户唤回做系统级体检与规则升级。

---

## 1. 启动步骤
1. 先生成最新体检快照：
   ```bash
   python3 scripts/cycle_orchestrator.py --mode audit-snapshot
   ```
2. 通读 `prompts/runtime/architect_audit_packet.md`、`memory/lifecycle_report.json`、`memory/research_frontier.json` 与最近 15 条 `memory/run_log.jsonl`。
3. 抽检 3～5 份最新 `db/repos/*.md`、全部 `db/insights/*.md` 与 `db/tombstones.json`。

## 2. 六维系统级审计清单（查真病，不搞表面文章）

| 审计维度 | 核心诊断问题 | 发现问题后的规则升级动作 |
| :--- | :--- | :--- |
| **1. 信噪比与评分偏差** | `scoring_model.json` 是否再次漏放水货仓或误杀高活好仓（如闭源发布仓、OpenDigger 延迟仓、小众强架构仓）？ | 调整 `db/scoring_model.json` 权重/豁免/惩罚并升级版本号 |
| **2. 知识提纯密度与防垃圾率** | `db/insights/` 是真的高密度干货，还是又退化成流水账？删除率是否过低导致 `db/repos/` 堆积，或过高导致误删？ | 收紧 `skills/06` 提纯标准，微调 `db/lifecycle_policy.json` 留存分权重与阈值 |
| **3. 提示词演化与研究发散度** | `extension_branches` 是否出现跑偏、循环重挖或深度失控？Worker 回传的 `key_discoveries` 是否空洞？ | 优化 `prompts/templates/worker_loop_template.md` 与 `prompt_compiler.py` 收敛逻辑 |
| **4. 门禁漏洞与幻觉模式** | Worker 是否反复犯某种当前 `--validate --strict` 没拦住的错误（如虚假代码路径、编造评论数、越权改私有文件）？ | 把新反例固化为 `scripts/patrol_gatekeeper.py` 确定性校验项与 `skills/03` 红线 |
| **5. 磁盘与本机防膨胀健康度** | `etag_cache.json`、`run_log.jsonl`、`builders_index.json`、旧 Prompt 是否有新增膨胀源？ | 补齐 `lifecycle_manager.py --gc-runtime` 清理规则与 `.gitignore` |
| **6. 调度稳定性与公私边界** | 定时任务是否频繁遇锁退出、API 限流或触发熔断？`prompts/runtime/` 与 `private/` 是否仍 100% 隔离？ | 优化 `cycle_orchestrator.py` 调度策略与 `ops/launchd/` 频率 |

## 3. 交付标准
1. 输出简明的《系统体检诊断单》（已验证正常项 vs 发现的真问题与证据）；
2. 直接落地对应的规则/脚本/模板升级（递增 `lifecycle_policy.json` / `scoring_model.json` 版本号）；
3. 跑通 `cycle_orchestrator.py --mode audit-snapshot` 与 `--validate --strict` 验证无回归，并在 `memory/run_log.jsonl` 追加 `mode: "architect_audit"` 记录；
4. 按 `private/user_preferences.md` 备好下一阶段给 Codex / Worker 的触发提示词。
