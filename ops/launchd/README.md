# macOS 定时巡检与多 AI 自动唤起指南（`ops/launchd/`）

> **核心理念**：定时任务永远只盯**固定命令**和**固定提示词路径**；研究进展、新发现、延伸方向与防重复名单全部由 `scripts/prompt_compiler.py` 自动写入 `prompts/runtime/*.md`，**永远不需要手动改定时任务配置**。

目录结构：

```text
ops/launchd/
├── com.billy.github-trend-radar.daily.plist.template   # 公开模板（占位符，无个人绝对路径）
├── com.billy.github-trend-radar.daily.local.plist      # 本机渲染产物（.gitignore 已忽略）
├── manage_launchd.sh                                   # 一键运维脚本（dry-run/install/status/run-now/logs/uninstall）
└── logs/                                               # 引擎与 Worker 运行日志（.gitignore 已忽略）
```

---

## 1. 一键运维脚本（推荐主路径）

脚本基于自身位置自动解析 `<PROJECT_ROOT>`（无需手工改路径），自动探测 `python3`（要求 ≥ 3.9）与 `gh` 并组装干净的 `PATH`。

```bash
# 1. 安全预览：只渲染到 ops/launchd/*.local.plist 并 plutil -lint，不触碰 ~/Library/LaunchAgents
bash ops/launchd/manage_launchd.sh dry-run --hour 9 --minute 15

# 2. 安装：渲染 + 校验 + 备份旧配置 + 复制到 ~/Library/LaunchAgents 并 launchctl bootstrap
bash ops/launchd/manage_launchd.sh install --hour 9 --minute 15

# 3. 检查：安装状态、launchctl 状态、调度锁内容、最近 15 行引擎日志
bash ops/launchd/manage_launchd.sh status

# 4. 立即触发一次（等价 launchctl kickstart -k gui/$(id -u)/com.billy.github-trend-radar.daily）
bash ops/launchd/manage_launchd.sh run-now

# 5. 查看最近 40 行引擎日志与最新一份 Worker 运行日志
bash ops/launchd/manage_launchd.sh logs

# 6. 卸载：launchctl bootout，并用 macOS trash 把已安装 plist 移入废纸篓（无 trash 时提示手工清理）
bash ops/launchd/manage_launchd.sh uninstall
```

- `dry-run` 是默认子命令：不带参数执行也只会渲染预览，绝不会改动系统 LaunchAgents。
- `install` 前会把旧安装配置备份为 `~/Library/LaunchAgents/com.billy.github-trend-radar.daily.plist.bak.<时间戳>`。
- 所有日志在 `<PROJECT_ROOT>/ops/launchd/logs/`，已被 `.gitignore` 忽略。

---

## 2. 两级自动化形态（按你的舒适度循序开启）

### 形态 A（推荐先启用）：定时 0-Token 引擎刷新 + 手动/外部 AI 固定触发

```bash
bash ops/launchd/manage_launchd.sh install --hour 9 --minute 15
```

每天 `09:15` 自动执行 `python3 scripts/cycle_orchestrator.py --mode daily-engine`（0 LLM Token）：

- 自动给 `etag_cache.json` 瘦身、滚动压缩超长日志；
- 自动全库巡检（16 种子仓 + 所有非种子活跃仓），并每 3 天扫一次 S/A 级人物动态发现冷门仓；
- 自动刷新想法匹配、缺口搜仓、审批分支搜仓（墓碑 0-Token 拦截）与派单队列；
- 自动重算全库 `RetentionScore` 与 Brain 唤醒标志；
- **自动编译更新 `prompts/runtime/worker_next_run.md` 与 `prompts/runtime/brain_next_run.md`**。

任何外部定时 AI 调度器（OpenClaw、Codex 定时/手工、DeepSeek Harness、Z code 等）只需绑定**固定不变的一句话**：

```text
请进入 <PROJECT_ROOT>，完整阅读并执行 prompts/runtime/worker_next_run.md。
```

高阶大脑（Codex，每周一次或命中 Brain 唤醒标志时）：

```text
请进入 <PROJECT_ROOT>，完整阅读并执行 prompts/runtime/brain_next_run.md。
```

### 形态 B（进阶全自动）：引擎跑完后自动唤起本机便宜模型 CLI

安装时通过 `--worker-cmd` 追加 `--exec-worker-cmd`，由 `scripts/worker_runner.py` 统一做安全唤起：

```bash
bash ops/launchd/manage_launchd.sh install --hour 9 --minute 15 \
  --worker-cmd "python3 scripts/worker_runner.py --adapter traecli --from-orchestrator"
```

内置适配器换一行即可（`--from-orchestrator` 必须保留，见第 3 节）：

| 本机 CLI | `--worker-cmd` 示例 |
| --- | --- |
| traecli（非交互 `traecli exec`） | `python3 scripts/worker_runner.py --adapter traecli --from-orchestrator` |
| codex | `python3 scripts/worker_runner.py --adapter codex --from-orchestrator` |
| claude | `python3 scripts/worker_runner.py --adapter claude --from-orchestrator` |
| 自定义便宜 CLI | `python3 scripts/worker_runner.py --adapter generic --from-orchestrator --cmd-template "my-cheap-cli '{trigger_text}'"` |

总控脚本自带三重安全保护：

1. 互斥文件锁（`memory/.radar.lock`）防止和正在运行的 Codex 撞车；
2. 队列为空或达到今日 `15` 仓上限时 0-Token 跳过；
3. 连续 `2` 次 `--validate --strict` 失败自动打开熔断器暂停唤起。

`worker_runner.py` 在总控保护之上再叠加一层：预检（提示词/顶部横幅/熔断/日预算/派单队列/调度锁）→ 超时保护（默认 1200s）→ 日志落盘 → 建卡增量探测 → 可选自动 `post-worker` 收尾。

---

## 3. `scripts/worker_runner.py` 使用说明

```bash
# 安全预演：只做全部预检并打印最终 argv，不启动子进程
python3 scripts/worker_runner.py --adapter traecli --dry-run
python3 scripts/worker_runner.py --adapter codex --dry-run
python3 scripts/worker_runner.py --adapter generic --cmd-template "my-cheap-cli '{trigger_text}'" --dry-run

# 手动触发一次（默认 arg 模式：把短触发语作为参数传给目标 CLI）
python3 scripts/worker_runner.py --adapter traecli --auto-post-worker

# stdin 模式：把 worker_next_run.md 全文通过标准输入喂给子进程
python3 scripts/worker_runner.py --adapter claude --input-mode stdin
```

关键参数：

| 参数 | 说明 |
| --- | --- |
| `--adapter traecli\|codex\|claude\|generic` | 内置命令预设（默认 `generic`，必须配合 `--cmd-template`） |
| `--cmd-template "..."` | 自定义模板，占位符：`{prompt_file}` `{prompt_rel}` `{workdir}` `{trigger_text}` `{bin}` |
| `--bin <path>` | 覆盖预设中的可执行文件名 |
| `--input-mode arg\|stdin` | `arg` 传短触发语（默认）；`stdin` 喂完整 Prompt 全文 |
| `--timeout <秒>` | 子进程超时（默认 1200），超时 terminate/kill 后返回 124 |
| `--dry-run` | 只预检并打印 argv、工作目录、剩余预算与计划消费仓数，退出码 0 |
| `--from-orchestrator` | 由 `cycle_orchestrator.py --exec-worker-cmd` 调用时使用：跳过锁冲突检查，且不递归调用 post-worker（父进程持有 `.radar.lock`，递归会死锁） |
| `--skip-lock-check` | 单独跳过 `memory/.radar.lock` 检查 |
| `--auto-post-worker` | 外部 CLI 成功且检测到新增仓卡（或新运行日志）时，自动调用 `cycle_orchestrator.py --mode post-worker --repos-done <N>` 闭环收尾 |
| `--root <dir>` | 项目根目录覆盖（单元测试沙箱用） |

0-Token 跳过条件（全部只读检查，任一命中即打印原因并以退出码 `0` 退出，不唤起任何外部 CLI）：

- `prompts/runtime/worker_next_run.md` 不存在；
- 顶部横幅（文件前 30 行）含 `[CIRCUIT BREAKER OPEN]` / `[DAILY CAP REACHED]` / `[QUEUE EMPTY]`。注意：正文操作说明里的同名字样在反引号中，不参与判定，避免正常派单被误杀；
- `memory/research_frontier.json` 的 `circuit_breaker.open == true`；
- 今日（UTC）`daily_worker_reads.count >= worker_daily_repo_cap`（取 `db/lifecycle_policy.json`，默认 15）；
- `memory/worker_missions.json` 的 `missions` 为空；
- `memory/.radar.lock` 被活进程持有（未传 `--skip-lock-check` / `--from-orchestrator` 时）。

退出码约定：

| 退出码 | 含义 |
| --- | --- |
| `0` | 预检跳过 / dry-run / 子进程成功 |
| `124` | 子进程超时，已被终止 |
| `2` | 用法错误（如 `generic` 未提供 `--cmd-template`） |
| 其他 | 透传外部 CLI 或自动收尾的退出码 |

日志：每次真实执行写入 `ops/launchd/logs/worker_<YYYYMMDD-HHMMSS>.log`，包含元信息、完整 argv、stdout、stderr、退出码、耗时与 `detected_repos_done`。

---

## 4. plist 模板占位符

公开模板 `com.billy.github-trend-radar.daily.plist.template` 不含任何个人绝对路径，`manage_launchd.sh` 渲染时替换：

| 占位符 | 渲染值 |
| --- | --- |
| `{{LABEL}}` | `com.billy.github-trend-radar.daily` |
| `{{PROJECT_ROOT}}` | 由脚本位置自动向上两级解析的 `<PROJECT_ROOT>` |
| `{{PYTHON_BIN}}` | `command -v python3` 且校验 ≥ 3.9 |
| `{{HOUR}}` / `{{MINUTE}}` | `--hour` / `--minute`（默认 9:15） |
| `{{PATH_ENV}}` | `~/.local/bin`、python3 / gh 所在目录、Homebrew 与系统目录，按顺序去重 |
| `{{EXTRA_ARGS}}` | 传入 `--worker-cmd` 时展开为 `--exec-worker-cmd` 两行，否则整行删除 |

渲染后脚本会自动执行 `plutil -lint` 校验；任何残留的 `{{...}}` 都会直接报错退出。

---

## 5. 备选：轻量 `crontab -e` 写法

如果更习惯 `cron` 而非 `launchd`：

```cron
15 9 * * * cd <PROJECT_ROOT> && /usr/bin/env python3 scripts/cycle_orchestrator.py --mode daily-engine >> ops/launchd/logs/daily_engine.out.log 2>&1
```

---

## 6. 常见问题

- **任务没跑**：先 `status` 确认 plist 已安装且 `launchctl print` 能看到任务；再看 `logs` 里 `daily_engine.err.log`。
- **日志目录不存在**：`install` 会自动创建 `ops/launchd/logs/`；手工安装时请先 `mkdir -p`。
- **HOMEBREW / gh 找不到**：模板的 `PATH` 来自安装时探测结果，Homebrew 路径变化后重新执行 `install` 即可刷新。
- **实跑停在启动、日志为空**。项目位于 macOS 文稿文件夹时，首次从 LaunchAgent 启动的 Python 可能需要文稿访问授权。处理系统提示后重新查看 `status` 和 `logs`，以本轮结束状态确认引擎已运行。
- **想暂停自动唤起但保留引擎**：改用不带 `--worker-cmd` 的 `install`，即回到形态 A。
