#!/bin/bash
# GitHub Trend Radar — macOS launchd 定时任务一键运维脚本。
# 兼容 macOS 默认 Bash 3.2（set -euo pipefail），不依赖第三方工具。
#
# 用法：
#   bash ops/launchd/manage_launchd.sh [dry-run|install|uninstall|status|run-now|logs] [选项]
# 选项：
#   --hour N          定时小时 0-23（默认 9）
#   --minute N        定时分钟 0-59（默认 15）
#   --worker-cmd CMD  追加 --exec-worker-cmd，自动唤起 scripts/worker_runner.py 或任意 Worker CLI
#   --output PATH     dry-run 渲染输出路径（默认 ops/launchd/<label>.local.plist）
#   -h, --help        显示帮助

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
TEMPLATE_PATH="$SCRIPT_DIR/com.billy.github-trend-radar.daily.plist.template"
LABEL="com.billy.github-trend-radar.daily"
LOCAL_PLIST="$SCRIPT_DIR/$LABEL.local.plist"
LAUNCH_AGENTS_DIR="$HOME/Library/LaunchAgents"
INSTALLED_PLIST="$LAUNCH_AGENTS_DIR/$LABEL.plist"
LOG_DIR="$SCRIPT_DIR/logs"
DOMAIN="gui/$(id -u)"

CMD=""
HOUR=9
MINUTE=15
WORKER_CMD=""
OUTPUT=""
PYTHON_BIN=""
GH_BIN=""
PATH_ENV=""

usage() {
  cat <<'EOF'
GitHub Trend Radar — macOS launchd 一键运维

用法：
  bash ops/launchd/manage_launchd.sh [命令] [选项]

命令：
  dry-run   （默认）渲染 plist 到本地并预览，绝不触碰 ~/Library/LaunchAgents
  install   渲染 + plutil 校验 + 安装到 ~/Library/LaunchAgents 并 bootstrap
  uninstall bootout 后用 macOS trash 移除已安装的 plist（无 trash 时提示手工清理）
  status    查看安装状态、launchctl 状态、调度锁内容与最近 15 行引擎日志
  run-now   立即 kickstart -k 触发一次（需已安装）
  logs      查看最近 40 行引擎日志与最新一份 Worker 运行日志

选项：
  --hour N          定时小时 0-23（默认 9）
  --minute N        定时分钟 0-59（默认 15）
  --worker-cmd CMD  形态 B：追加 --exec-worker-cmd，支持任意本机便宜模型 CLI
  --output PATH     dry-run 渲染输出路径（默认 ops/launchd/<label>.local.plist）
  -h, --help        显示本帮助

示例：
  bash ops/launchd/manage_launchd.sh dry-run --hour 9 --minute 15
  bash ops/launchd/manage_launchd.sh install --hour 9 --minute 15 \
    --worker-cmd "python3 scripts/worker_runner.py --adapter traecli --from-orchestrator"
  bash ops/launchd/manage_launchd.sh status
EOF
}

info() { echo "[INFO] $*"; }
ok() { echo "[OK] $*"; }
warn() { echo "[WARN] $*" >&2; }
err() { echo "[ERROR] $*" >&2; }

require_int() {
  local name="$1" value="$2" min="$3" max="$4"
  case "$value" in
    ''|*[!0-9]*)
      err "$name 必须是 $min-$max 的整数，收到：$value"
      exit 1
      ;;
  esac
  if [ "$value" -lt "$min" ] || [ "$value" -gt "$max" ]; then
    err "$name 必须是 $min-$max 的整数，收到：$value"
    exit 1
  fi
}

require_macos() {
  if [ "$(uname -s)" != "Darwin" ]; then
    err "该子命令依赖 macOS launchctl，请在 macOS 上运行。"
    exit 1
  fi
}

detect_python() {
  local candidate=""
  candidate="$(command -v python3 || true)"
  if [ -z "$candidate" ]; then
    err "未找到 python3，请先安装 Python 3.9+。"
    exit 1
  fi
  if ! "$candidate" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)' >/dev/null 2>&1; then
    err "$candidate 版本低于 3.9，请升级或改用 --PATH 中更合适的 python3。"
    exit 1
  fi
  PYTHON_BIN="$candidate"
}

detect_gh() {
  GH_BIN="$(command -v gh || true)"
}

build_path_env() {
  local dirs="" d
  local candidates
  candidates="$HOME/.local/bin:$(dirname "$PYTHON_BIN")"
  if [ -n "$GH_BIN" ]; then
    candidates="$candidates:$(dirname "$GH_BIN")"
  fi
  candidates="$candidates:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
  local old_ifs="$IFS"
  IFS=':'
  for d in $candidates; do
    [ -n "$d" ] || continue
    case ":$dirs:" in
      *":$d:"*) ;;
      *) dirs="${dirs:+$dirs:}$d" ;;
    esac
  done
  IFS="$old_ifs"
  PATH_ENV="$dirs"
}

xml_escape() {
  printf '%s' "$1" | sed -e 's/&/\&amp;/g' -e 's/</\&lt;/g' -e 's/>/\&gt;/g'
}

render_plist() {
  local output="$1"
  if [ ! -f "$TEMPLATE_PATH" ]; then
    err "模板不存在：$TEMPLATE_PATH"
    exit 1
  fi
  local escaped_root escaped_python escaped_label escaped_path escaped_worker line
  escaped_root="$(xml_escape "$PROJECT_ROOT")"
  escaped_python="$(xml_escape "$PYTHON_BIN")"
  escaped_label="$(xml_escape "$LABEL")"
  escaped_path="$(xml_escape "$PATH_ENV")"
  escaped_worker="$(xml_escape "$WORKER_CMD")"

  mkdir -p "$(dirname "$output")"
  : > "$output"
  while IFS= read -r line || [ -n "$line" ]; do
    case "$line" in
      *'{{EXTRA_ARGS}}'*)
        if [ -n "$WORKER_CMD" ]; then
          {
            printf '    <string>--exec-worker-cmd</string>\n'
            printf '    <string>%s</string>\n' "$escaped_worker"
          } >> "$output"
        fi
        ;;
      *)
        line="${line//'{{LABEL}}'/$escaped_label}"
        line="${line//'{{PROJECT_ROOT}}'/$escaped_root}"
        line="${line//'{{PYTHON_BIN}}'/$escaped_python}"
        line="${line//'{{PATH_ENV}}'/$escaped_path}"
        line="${line//'{{HOUR}}'/$HOUR}"
        line="${line//'{{MINUTE}}'/$MINUTE}"
        printf '%s\n' "$line" >> "$output"
        ;;
    esac
  done < "$TEMPLATE_PATH"

  if grep -q '{{' "$output"; then
    err "渲染结果仍残留未替换占位符，请检查模板：$output"
    exit 1
  fi
}

lint_plist() {
  local file="$1"
  if [ "$(uname -s)" = "Darwin" ] && command -v plutil >/dev/null 2>&1; then
    if plutil -lint "$file" >/dev/null 2>&1; then
      ok "plutil -lint 校验通过：$file"
    else
      err "plutil -lint 校验失败：$file"
      plutil -lint "$file" >&2 || true
      exit 1
    fi
  else
    info "当前系统无 plutil，跳过 plist 语法校验。"
  fi
}

print_summary() {
  local output="$1" worker_state
  if [ -n "$WORKER_CMD" ]; then
    worker_state="已启用（形态 B）→ $WORKER_CMD"
  else
    worker_state="未启用（形态 A：纯 0-Token 引擎）"
  fi
  echo "----------------------------------------"
  echo "项目根目录 : $PROJECT_ROOT"
  echo "Python     : $PYTHON_BIN"
  echo "gh         : ${GH_BIN:-未找到（可选，联网巡检建议安装）}"
  echo "计划时间   : 每天 ${HOUR}:$(printf '%02d' "$MINUTE")"
  echo "Worker 唤起: $worker_state"
  echo "PATH 环境  : $PATH_ENV"
  echo "渲染输出   : $output"
  echo "----------------------------------------"
}

cmd_dry_run() {
  detect_python
  detect_gh
  build_path_env
  local output="${OUTPUT:-$LOCAL_PLIST}"
  render_plist "$output"
  lint_plist "$output"
  ok "dry-run 完成：未触碰 ~/Library/LaunchAgents（真实安装请执行 install）"
  print_summary "$output"
  info "确认无误后执行：bash ops/launchd/manage_launchd.sh install"
}

cmd_install() {
  require_macos
  detect_python
  detect_gh
  build_path_env

  render_plist "$LOCAL_PLIST"
  lint_plist "$LOCAL_PLIST"

  mkdir -p "$LOG_DIR"
  mkdir -p "$LAUNCH_AGENTS_DIR"

  launchctl bootout "$DOMAIN" "$INSTALLED_PLIST" 2>/dev/null || true
  launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true

  if [ -f "$INSTALLED_PLIST" ]; then
    local backup="$INSTALLED_PLIST.bak.$(date +%Y%m%d-%H%M%S)"
    cp "$INSTALLED_PLIST" "$backup"
    info "已备份旧配置：$backup"
  fi

  cp "$LOCAL_PLIST" "$INSTALLED_PLIST"
  launchctl bootstrap "$DOMAIN" "$INSTALLED_PLIST"
  ok "已安装并加载 launchd 任务：$LABEL"
  print_summary "$INSTALLED_PLIST"
  echo "后续检查命令："
  echo "  bash ops/launchd/manage_launchd.sh status"
  echo "  bash ops/launchd/manage_launchd.sh run-now"
  echo "  bash ops/launchd/manage_launchd.sh logs"
}

cmd_uninstall() {
  require_macos
  launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
  launchctl bootout "$DOMAIN" "$INSTALLED_PLIST" 2>/dev/null || true
  if [ ! -f "$INSTALLED_PLIST" ]; then
    info "未发现已安装的 plist：$INSTALLED_PLIST"
    return 0
  fi
  if command -v trash >/dev/null 2>&1; then
    trash "$INSTALLED_PLIST"
    ok "已移入系统废纸篓：$INSTALLED_PLIST"
  else
    warn "未找到 trash 命令；为避免永久删除，请手工将以下文件拖入废纸篓："
    warn "  $INSTALLED_PLIST"
  fi
}

cmd_status() {
  echo "== launchd 安装状态 =="
  if [ -f "$INSTALLED_PLIST" ]; then
    ok "已安装：$INSTALLED_PLIST"
  else
    info "未安装（$INSTALLED_PLIST 不存在），可先运行 manage_launchd.sh install"
  fi

  if [ "$(uname -s)" = "Darwin" ] && command -v launchctl >/dev/null 2>&1; then
    if launchctl print "$DOMAIN/$LABEL" >/dev/null 2>&1; then
      echo "== launchctl print =="
      launchctl print "$DOMAIN/$LABEL" | sed -n '1,12p'
    else
      info "launchctl 未加载该任务（可能尚未 install）。"
    fi
  else
    info "非 macOS 环境，跳过 launchctl 检查。"
  fi

  echo "== 调度锁 =="
  if [ -f "$PROJECT_ROOT/memory/.radar.lock" ]; then
    cat "$PROJECT_ROOT/memory/.radar.lock" || true
    echo ""
  else
    info "当前无 memory/.radar.lock"
  fi

  echo "== 最近引擎日志（15 行）=="
  local f
  for f in "$LOG_DIR/daily_engine.out.log" "$LOG_DIR/daily_engine.err.log"; do
    if [ -f "$f" ]; then
      echo "--- $f ---"
      tail -n 15 "$f" || true
    else
      info "暂无日志：$f"
    fi
  done
}

cmd_run_now() {
  require_macos
  if [ ! -f "$INSTALLED_PLIST" ]; then
    err "尚未安装定时任务。请先运行：bash ops/launchd/manage_launchd.sh install"
    return 1
  fi
  if ! launchctl print "$DOMAIN/$LABEL" >/dev/null 2>&1; then
    err "plist 已存在但任务未加载，请重新执行 install 或手工 launchctl bootstrap。"
    return 1
  fi
  launchctl kickstart -k "$DOMAIN/$LABEL"
  ok "已触发一次立即运行，稍后用 status / logs 查看结果。"
}

cmd_logs() {
  local f latest=""
  for f in "$LOG_DIR/daily_engine.out.log" "$LOG_DIR/daily_engine.err.log"; do
    if [ -f "$f" ]; then
      echo "--- $f（最近 40 行）---"
      tail -n 40 "$f" || true
    else
      info "暂无日志：$f"
    fi
  done
  latest="$(ls -t "$LOG_DIR"/worker_*.log 2>/dev/null | head -n 1 || true)"
  if [ -n "$latest" ]; then
    echo "--- 最新 Worker 日志：$latest（最近 40 行）---"
    tail -n 40 "$latest" || true
  else
    info "暂无 Worker 运行日志（$LOG_DIR/worker_*.log）"
  fi
}

while [ $# -gt 0 ]; do
  case "$1" in
    dry-run|install|uninstall|status|run-now|logs)
      CMD="$1"
      shift
      ;;
    --hour)
      [ $# -ge 2 ] || { err "--hour 需要参数"; exit 1; }
      HOUR="$2"
      shift 2
      ;;
    --minute)
      [ $# -ge 2 ] || { err "--minute 需要参数"; exit 1; }
      MINUTE="$2"
      shift 2
      ;;
    --worker-cmd)
      [ $# -ge 2 ] || { err "--worker-cmd 需要参数"; exit 1; }
      WORKER_CMD="$2"
      shift 2
      ;;
    --output)
      [ $# -ge 2 ] || { err "--output 需要参数"; exit 1; }
      OUTPUT="$2"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      err "未知参数或子命令：$1"
      usage >&2
      exit 1
      ;;
  esac
done

CMD="${CMD:-dry-run}"
require_int "--hour" "$HOUR" 0 23
require_int "--minute" "$MINUTE" 0 59

case "$CMD" in
  dry-run) cmd_dry_run ;;
  install) cmd_install ;;
  uninstall) cmd_uninstall ;;
  status) cmd_status ;;
  run-now) cmd_run_now ;;
  logs) cmd_logs ;;
esac
