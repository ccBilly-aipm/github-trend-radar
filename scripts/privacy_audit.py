#!/usr/bin/env python3
"""公私边界硬审计与 Git Pre-commit 护栏（零依赖，Python 3.9+ 标准库）。

三类检查：
  --check-gitignore : .gitignore 必须覆盖全部核心私有路径
  --check-git       : 私有文件不得被 Git tracked / staged（非 Git 仓库自动跳过）
  --check-files     : 待公开文件凭据正则扫描、公开数据资产交叉泄露扫描、
                      公开文档本机路径预警（WARN，--strict 升级为 FAIL）、
                      可选 private/privacy_blocklist.txt 敏感词扫描

默认（无子参数）执行上述三类检查。退出码：0 = 通过，1 = 存在 FAIL。
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parent.parent

REQUIRED_IGNORES = (
    "private/",
    "db/ideas/*",
    "dashboard/private_data.js",
    "prompts/runtime/",
    "prompts/dev/",
    "memory/etag_cache.json",
    "memory/idea_matches.json",
    "memory/worker_missions.json",
    "memory/research_frontier.json",
    "memory/lifecycle_report.json",
    "memory/.radar.lock",
    "memory/.trash/",
    "ops/launchd/*.local.plist",
    ".env",
)

IGNORE_PROBES = {
    "private/": "private/probe_anchor.md",
    "db/ideas/*": "db/ideas/20990101-probe-anchor.md",
    "dashboard/private_data.js": "dashboard/private_data.js",
    "prompts/runtime/": "prompts/runtime/probe_anchor.md",
    "prompts/dev/": "prompts/dev/probe_spec.md",
    "memory/etag_cache.json": "memory/etag_cache.json",
    "memory/idea_matches.json": "memory/idea_matches.json",
    "memory/worker_missions.json": "memory/worker_missions.json",
    "memory/research_frontier.json": "memory/research_frontier.json",
    "memory/lifecycle_report.json": "memory/lifecycle_report.json",
    "memory/.radar.lock": "memory/.radar.lock",
    "memory/.trash/": "memory/.trash/probe_card.md",
    "ops/launchd/*.local.plist": "ops/launchd/probe.local.plist",
    ".env": ".env",
}

DATA_ARTIFACT_GLOBS = (
    "public_trends.json",
    "llms.txt",
    "dashboard/data.js",
    "db/insights/*.md",
    "db/tombstones.json",
    "db/repos/*.md",
    "db/repos_index.json",
    "db/builders_index.json",
)

SECRET_PATTERNS = (
    ("GitHub PAT (classic)", re.compile(r"ghp_[A-Za-z0-9]{20,}")),
    ("GitHub PAT (fine-grained)", re.compile(r"github_pat_[A-Za-z0-9_]{20,}")),
    ("API key (sk-)", re.compile(r"(?<![A-Za-z0-9])sk-[A-Za-z0-9]{20,}")),
    ("Google API key", re.compile(r"AIza[0-9A-Za-z\-_]{20,}")),
    (
        "Authorization Bearer token",
        re.compile(
            r"Authorization\s*[:=]\s*Bearer\s+(?!<|\{\{|\.\.\.|placeholder|xxxx|REDACTED\b)[A-Za-z0-9\-_.]{16,}"
        ),
    ),
)

PRIVATE_REF_RE = re.compile(
    r"(?:private/[\w.@%+#/\-]*|db/ideas/20\d{2,}[\w.@%+#/\-]*)"
)
HOME_PATH_RE = re.compile(r"/(?:Users|home)/[^/\s]+/")

EXCLUDED_REL_PREFIXES = ("tests/", "prompts/dev/")
EXCLUDED_DIR_NAMES = {".git", "__pycache__", "node_modules", ".venv", ".mypy_cache"}

NEGATION_CONTEXT_RE = re.compile(r"严禁|禁止|不可|不得|勿|must\s+not|do\s+not|forbidden", re.I)


# ---------------------------------------------------------------------------
# 报告容器
# ---------------------------------------------------------------------------

class AuditReport:
    def __init__(self) -> None:
        self.errors: list = []
        self.warnings: list = []
        self.infos: list = []
        self.checked_files_count = 0
        self.hook_installed = False

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)

    def info(self, message: str) -> None:
        self.infos.append(message)

    def apply_strict(self, strict: bool) -> None:
        if strict and self.warnings:
            self.errors.extend("[strict] " + w for w in self.warnings)
            self.warnings = []

    def as_dict(self) -> dict:
        return {
            "ok": not self.errors,
            "errors": list(self.errors),
            "warnings": list(self.warnings),
            "infos": list(self.infos),
            "checked_files_count": self.checked_files_count,
            "hook_installed": self.hook_installed,
        }


# ---------------------------------------------------------------------------
# .gitignore 解析与匹配（覆盖本仓库所需子集：目录、通配、取反）
# ---------------------------------------------------------------------------

def load_gitignore_rules(root: Path) -> list:
    gitignore = root / ".gitignore"
    if not gitignore.exists():
        return []
    rules = []
    for raw in gitignore.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        negated = line.startswith("!")
        if negated:
            line = line[1:].strip()
        if not line:
            continue
        rules.append((negated, line))
    return rules


def _pattern_matches(rel: str, pattern: str) -> bool:
    rel = rel.strip("/")
    if not rel:
        return False
    dir_only = pattern.endswith("/")
    pat = pattern.rstrip("/")
    if not pat:
        return False
    anchored = pat.startswith("/") or "/" in pat
    pat = pat.lstrip("/")
    if pat.startswith("**/"):
        pat = pat[3:]
        anchored = "/" in pat
    parts = rel.split("/")
    candidates = []
    if anchored:
        candidates.append(rel)
    else:
        candidates.extend(parts)
    for cand in candidates:
        if dir_only:
            if cand == pat or cand.startswith(pat + "/"):
                return True
        if fnmatch.fnmatchcase(cand, pat):
            return True
    for i in range(1, len(parts)):
        prefix = "/".join(parts[:i])
        if fnmatch.fnmatchcase(prefix, pat):
            return True
    return False


def is_ignored(rel: str, rules: list) -> bool:
    rel = rel.strip("/")
    ignored = False
    for negated, pattern in rules:
        if _pattern_matches(rel, pattern):
            ignored = not negated
    return ignored


def _private_patterns(rules: list) -> list:
    patterns = [(False, p) for p in REQUIRED_IGNORES]
    patterns.extend(rules)
    return patterns


# ---------------------------------------------------------------------------
# 检查 1：.gitignore 覆盖核心私有路径
# ---------------------------------------------------------------------------

def check_gitignore(root: Path, report: AuditReport) -> None:
    gitignore = root / ".gitignore"
    if not gitignore.exists():
        report.error(".gitignore 不存在：公开仓库必须首先建立公私双轨隔离规则")
        return
    rules = load_gitignore_rules(root)
    if not rules:
        report.error(".gitignore 为空：公开仓库必须声明核心私有路径")
        return
    for required in REQUIRED_IGNORES:
        probe = IGNORE_PROBES[required]
        if not is_ignored(probe, rules):
            report.error(".gitignore 缺少核心私有路径规则: %s（探针 %s 未被忽略）" % (required, probe))
    report.info(".gitignore 核心私有路径覆盖率检查完成（%d 条必需规则）" % len(REQUIRED_IGNORES))


# ---------------------------------------------------------------------------
# 检查 2：Git tracked / staged 私有文件
# ---------------------------------------------------------------------------

def _git_lines(root: Path, args: list):
    try:
        proc = subprocess.run(
            ["git", "-C", str(root)] + args,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as exc:
        return None, str(exc)
    if proc.returncode != 0:
        return None, (proc.stderr or "").strip()
    return [line for line in proc.stdout.splitlines() if line.strip()], ""


def check_git(root: Path, report: AuditReport, require_git: bool = False) -> None:
    if not (root / ".git").exists():
        if require_git:
            report.error("当前目录不是 Git 仓库（--require-git 要求必须初始化 Git）")
        else:
            report.info("尚未初始化 Git 仓库，跳过 git tracked 检查")
        return
    rules = _private_patterns(load_gitignore_rules(root))
    for label, args in (
        ("tracked", ["ls-files"]),
        ("staged", ["diff", "--cached", "--name-only"]),
    ):
        lines, err = _git_lines(root, args)
        if lines is None:
            report.warn("无法执行 git %s 私有文件检查：%s" % (" ".join(args), err or "unknown error"))
            continue
        for rel in lines:
            if is_ignored(rel, rules):
                if label == "tracked":
                    report.error("私有文件已被 Git 跟踪: %s（请 git rm --cached 后确认 .gitignore）" % rel)
                else:
                    report.error("私有文件已进入 Git 暂存区: %s（禁止 commit）" % rel)
    report.info("Git tracked / staged 私有文件检查完成")


# ---------------------------------------------------------------------------
# 检查 3：公开文件内容扫描
# ---------------------------------------------------------------------------

def _is_excluded_dir(rel_dir: str) -> bool:
    if not rel_dir:
        return False
    if rel_dir in ("tests", "prompts/dev"):
        return True
    return any(rel_dir.startswith(prefix) for prefix in EXCLUDED_REL_PREFIXES)


def _iter_public_files(root: Path, rules: list):
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = os.path.relpath(dirpath, root)
        if rel_dir == ".":
            rel_dir = ""
        kept = []
        for name in sorted(dirnames):
            rel_child = name if not rel_dir else rel_dir + "/" + name
            if name in EXCLUDED_DIR_NAMES:
                continue
            if _is_excluded_dir(rel_child):
                continue
            if is_ignored(rel_child, rules):
                continue
            kept.append(name)
        dirnames[:] = kept
        for name in sorted(filenames):
            rel = name if not rel_dir else rel_dir + "/" + name
            if is_ignored(rel, rules):
                continue
            yield Path(dirpath) / name, rel


def _read_text(path: Path):
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if b"\x00" in data[:8192]:
        return None
    return data.decode("utf-8", errors="replace")


def _mask(token: str) -> str:
    token = token.strip()
    if len(token) <= 6:
        return token[:1] + "***"
    return token[:4] + "***" + token[-2:]


def _mask_word(word: str) -> str:
    if len(word) <= 2:
        return "***"
    return word[0] + "*" * max(3, len(word) - 2) + word[-1]


def _is_data_artifact(rel: str) -> bool:
    return any(fnmatch.fnmatchcase(rel, pattern) for pattern in DATA_ARTIFACT_GLOBS)


def _schema_span(text: str):
    """返回 db/tombstones.json 中 _schema 说明块的字符区间，供精准豁免。"""
    marker = '"_schema"'
    idx = text.find(marker)
    if idx < 0:
        return None
    colon = text.find(":", idx + len(marker))
    if colon < 0:
        return None
    start = colon + 1
    while start < len(text) and text[start] in " \t\r\n":
        start += 1
    try:
        _, end = json.JSONDecoder().raw_decode(text, start)
    except ValueError:
        return None
    return start, end


def _load_blocklist(root: Path) -> list:
    path = root / "private" / "privacy_blocklist.txt"
    if not path.exists():
        return []
    words = []
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        words.append(line)
    return words


def check_files(root: Path, report: AuditReport) -> None:
    if not root.exists():
        report.error("审计根目录不存在: %s" % root)
        return
    rules = load_gitignore_rules(root)
    blocklist = _load_blocklist(root)
    scanned = 0
    for path, rel in _iter_public_files(root, rules):
        text = _read_text(path)
        if text is None:
            continue
        scanned += 1
        schema_span = _schema_span(text) if rel == "db/tombstones.json" else None
        schema_lines = set()
        if schema_span is not None:
            start, end = schema_span
            first = text.count("\n", 0, start)
            last = text.count("\n", 0, end)
            schema_lines = set(range(first, last + 1))

        artifact = _is_data_artifact(rel)
        for lineno, line in enumerate(text.splitlines(), start=1):
            if not line.strip():
                continue

            for label, regex in SECRET_PATTERNS:
                for match in regex.finditer(line):
                    report.error(
                        "疑似凭据泄露（%s）: %s:%d -> %s" % (label, rel, lineno, _mask(match.group(0)))
                    )

            if artifact and (lineno - 1) not in schema_lines:
                exempt_rule_line = rel == "db/insights/README.md" and NEGATION_CONTEXT_RE.search(line)
                if not exempt_rule_line:
                    for match in PRIVATE_REF_RE.finditer(line):
                        report.error(
                            "公开数据资产引用私有路径: %s:%d -> %s" % (rel, lineno, match.group(0))
                        )
                for match in HOME_PATH_RE.finditer(line):
                    report.error(
                        "公开数据资产包含本机绝对家目录路径: %s:%d -> %s" % (rel, lineno, match.group(0))
                    )
            else:
                for match in HOME_PATH_RE.finditer(line):
                    report.warn(
                        "公开文档/模板硬编码本机家目录路径: %s:%d -> %s（开源前请替换为通用占位符）"
                        % (rel, lineno, match.group(0))
                    )

            for word in blocklist:
                if word.lower() in line.lower():
                    report.error(
                        "命中私有敏感词黑名单: %s:%d -> %s" % (rel, lineno, _mask_word(word))
                    )

    report.checked_files_count = scanned
    if blocklist:
        report.info("私有敏感词黑名单扫描已启用（%d 个词条，仅输出脱敏标记）" % len(blocklist))
    else:
        report.info("未配置 private/privacy_blocklist.txt，跳过可选敏感词黑名单扫描")


# ---------------------------------------------------------------------------
# 安装 pre-commit hook
# ---------------------------------------------------------------------------

HOOK_BODY = """#!/bin/sh
# 公私边界硬审计（由 scripts/privacy_audit.py --install-hook 生成）
cd "$(git rev-parse --show-toplevel)" || exit 1
exec python3 scripts/privacy_audit.py --check-gitignore --check-git --check-files
"""


def install_hook(root: Path, report: AuditReport) -> None:
    git_dir = root / ".git"
    if not git_dir.is_dir():
        report.info("尚未初始化 Git 仓库（未找到 .git 目录）：请先执行 git init，再重新运行 --install-hook")
        return
    hooks_dir = git_dir / "hooks"
    try:
        hooks_dir.mkdir(parents=True, exist_ok=True)
        hook = hooks_dir / "pre-commit"
        hook.write_text(HOOK_BODY, encoding="utf-8")
        os.chmod(hook, 0o755)
    except OSError as exc:
        report.error("安装 pre-commit hook 失败: %s" % exc)
        return
    report.hook_installed = True
    report.info("已安装可执行 pre-commit hook: .git/hooks/pre-commit")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def run_audit(root: Path, check_gitignore_flag: bool, check_git_flag: bool, check_files_flag: bool,
              strict: bool, require_git: bool, install_hook_flag: bool) -> AuditReport:
    report = AuditReport()
    report.info("审计根目录: %s" % root)
    if install_hook_flag:
        install_hook(root, report)
    if check_gitignore_flag:
        check_gitignore(root, report)
    if check_git_flag:
        check_git(root, report, require_git=require_git)
    if check_files_flag:
        check_files(root, report)
    report.apply_strict(strict)
    return report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="公私边界硬审计与 Git Pre-commit 护栏")
    parser.add_argument("--root", default=str(DEFAULT_ROOT), help="项目根目录（默认脚本所在仓库根目录）")
    parser.add_argument("--check-gitignore", action="store_true", help="检查 .gitignore 是否覆盖全部核心私有路径")
    parser.add_argument("--check-git", action="store_true", help="检查私有文件是否被 Git tracked / staged")
    parser.add_argument("--check-files", action="store_true", help="扫描全部待公开文件的内容泄露风险")
    parser.add_argument("--require-git", action="store_true", help="要求当前目录必须是 Git 仓库")
    parser.add_argument("--install-hook", action="store_true", help="安装 .git/hooks/pre-commit 护栏")
    parser.add_argument("--json", action="store_true", help="输出结构化 JSON 审计报告")
    parser.add_argument("--strict", action="store_true", help="将所有 WARN 升级为 FAIL")
    args = parser.parse_args(argv)

    explicit_checks = args.check_gitignore or args.check_git or args.check_files
    defaults = not explicit_checks and not args.install_hook
    check_gitignore_flag = args.check_gitignore or defaults
    check_git_flag = args.check_git or defaults
    check_files_flag = args.check_files or defaults

    root = Path(args.root).expanduser()
    report = run_audit(
        root,
        check_gitignore_flag=check_gitignore_flag,
        check_git_flag=check_git_flag,
        check_files_flag=check_files_flag,
        strict=args.strict,
        require_git=args.require_git,
        install_hook_flag=args.install_hook,
    )

    if args.json:
        print(json.dumps(report.as_dict(), ensure_ascii=False, indent=2))
    else:
        for message in report.infos:
            print("[INFO] " + message)
        for message in report.errors:
            print("[FAIL] " + message)
        for message in report.warnings:
            print("[WARN] " + message)
        if report.errors:
            print(
                "[FAIL] 公私边界审计未通过：%d FAIL，%d WARN，检查 %d 个公开文件"
                % (len(report.errors), len(report.warnings), report.checked_files_count)
            )
        else:
            print(
                "[OK] 公私边界审计通过：0 FAIL，%d WARN，检查 %d 个公开文件"
                % (len(report.warnings), report.checked_files_count)
            )
    return 0 if not report.errors else 1


if __name__ == "__main__":
    sys.exit(main())
