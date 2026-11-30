"""Shared GitHub REST authentication, atomic JSON I/O, bounded ETag caching, and tombstones."""

from __future__ import annotations

import json
import os
import re
import shutil
import ssl
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from http.client import IncompleteRead
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
GITHUB_API_ORIGIN = "https", "api.github.com"
TRANSIENT_CONNECTION_ERRORS = (ConnectionError, TimeoutError, ssl.SSLEOFError, IncompleteRead)

DEFAULT_FORBIDDEN_CACHE_SUBSTRINGS = (
    "/compare/",
    "/commits/",
    "/commits?",
    "/issues?",
    "/search/",
    "/events/",
)
DEFAULT_ALLOWED_CACHE_PATTERNS = (
    re.compile(r"^/repos/[^/]+/[^/]+$"),
    re.compile(r"^/repos/[^/]+/[^/]+/releases/latest$"),
    re.compile(r"^/repos/[^/]+/[^/]+/releases\?per_page=1$"),
)
DEFAULT_MAX_CACHE_ENTRY_BYTES = 65536


def _atomic_file_mode(path: Path) -> int:
    """Use public permissions for release assets and owner-only access for local state."""
    if path.match("dashboard/private_data.js"):
        return 0o600
    for parent in path.parents:
        # On macOS, the system's /private can also prefix paths in a temporary directory.
        if parent.name == "private" and parent != Path("/private"):
            return 0o600
        if parent.name == "memory" and path != parent / "run_log.jsonl":
            return 0o600
        if parent.match("db/ideas") and path not in (parent / "_template.md", parent / "_schema.json"):
            return 0o600
        if parent.match("prompts/runtime") or parent.match("prompts/dev"):
            return 0o600
    return 0o644


def atomic_save_json(path: Path, data) -> None:
    """Crash-safe atomic JSON write (temp file in same directory + os.replace)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    # The staging directory owns only this write's temporary file, including on error.
    with tempfile.TemporaryDirectory(prefix=f".{path.name}.", dir=path.parent) as staging:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=staging, delete=False) as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fchmod(f.fileno(), _atomic_file_mode(path))
            os.fsync(f.fileno())
        os.replace(f.name, path)


def atomic_write_text(path: Path, content: str) -> None:
    """Crash-safe atomic text write (temp file in same directory + os.replace)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f".{path.name}.", dir=path.parent) as staging:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=staging, delete=False) as f:
            f.write(content)
            f.flush()
            os.fchmod(f.fileno(), _atomic_file_mode(path))
            os.fsync(f.fileno())
        os.replace(f.name, path)


SAFE_TRASH_BIN = Path("/usr/bin/trash")


def safe_trash_file(path: Path, allowed_parent: Path, fallback_trash_root: Path | None = None) -> str:
    """Move one approved regular file into the macOS trash or an isolated fallback directory."""
    if allowed_parent.is_symlink():
        raise ValueError(f"拒绝操作符号链接目录 {allowed_parent}")
    if path.parent != allowed_parent:
        raise ValueError(f"拒绝清理非预期路径 {path}（父目录应为 {allowed_parent}）")
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"拒绝清理非普通文件 {path}")

    force_fallback = os.environ.get("RADAR_FORCE_FALLBACK_TRASH") == "1"
    if not force_fallback and SAFE_TRASH_BIN.exists() and os.access(SAFE_TRASH_BIN, os.X_OK):
        subprocess.run([str(SAFE_TRASH_BIN), str(path)], check=True)
        return "macos_trash"

    trash_root = Path(fallback_trash_root) if fallback_trash_root else (ROOT / "memory" / ".trash")
    dest_dir = trash_root / datetime.now().strftime("%Y%m%d-%H%M%S")
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / path.name
    index = 1
    while dest.exists():
        dest = dest_dir / f"{path.stem}.{index}{path.suffix}"
        index += 1
    shutil.move(str(path), str(dest))
    return "fallback_trash"


def load_active_tombstones(db_dir: Path | None = None) -> dict[str, dict]:
    """Return lowercase full_name -> tombstone item for entries still inside cooldown_until."""
    target_dir = db_dir or (ROOT / "db")
    tomb_path = target_dir / "tombstones.json"
    if not tomb_path.exists():
        return {}
    try:
        raw = json.loads(tomb_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    active: dict[str, dict] = {}
    for key, item in (raw.get("items") or {}).items():
        if not isinstance(item, dict):
            continue
        cooldown = str(item.get("cooldown_until") or "2099-12-31")[:10]
        if cooldown >= today:
            active[key.lower()] = item
    return active


def is_cacheable_github_url(url: str) -> bool:
    parts = urlsplit(url)
    path_with_q = parts.path + (f"?{parts.query}" if parts.query else "")
    if any(sub in path_with_q for sub in DEFAULT_FORBIDDEN_CACHE_SUBSTRINGS):
        return False
    return any(pat.match(path_with_q) for pat in DEFAULT_ALLOWED_CACHE_PATTERNS)


def compact_cached_payload(url: str, body):
    """Strip bloated fields (such as release assets arrays or long release bodies) from cached metadata."""
    parts = urlsplit(url)
    path = parts.path

    def shrink_release(rel: dict) -> dict:
        return {
            "tag_name": rel.get("tag_name", ""),
            "name": rel.get("name", ""),
            "prerelease": rel.get("prerelease", False),
            "published_at": rel.get("published_at", ""),
            "html_url": rel.get("html_url", ""),
        }

    if path.endswith("/releases/latest") and isinstance(body, dict):
        return shrink_release(body)
    if path.endswith("/releases") and isinstance(body, list):
        return [shrink_release(r) for r in body[:3] if isinstance(r, dict)]
    if re.match(r"^/repos/[^/]+/[^/]+$", path) and isinstance(body, dict):
        keep_keys = (
            "full_name",
            "html_url",
            "description",
            "stargazers_count",
            "forks_count",
            "open_issues_count",
            "has_issues",
            "archived",
            "fork",
            "default_branch",
            "pushed_at",
            "updated_at",
            "language",
            "license",
        )
        return {k: body.get(k) for k in keep_keys if k in body}
    return body


def prune_etag_cache(
    etag_cache: dict,
    ttl_days: int = 14,
    max_bytes: int = 2_000_000,
) -> tuple[dict, dict]:
    """Remove non-cacheable bloated endpoints, expired entries, and enforce hard byte cap."""
    now = datetime.now(timezone.utc)
    cutoff = (now - timedelta(days=ttl_days)).strftime("%Y-%m-%d")
    today = now.strftime("%Y-%m-%d")

    kept: list[tuple[str, str, int, dict]] = []
    removed_forbidden = 0
    removed_expired = 0
    removed_oversize = 0
    removed_evicted = 0

    for url, entry in (etag_cache or {}).items():
        if not isinstance(entry, dict) or not is_cacheable_github_url(url):
            removed_forbidden += 1
            continue
        cached_at = str(entry.get("cached_at") or today)[:10]
        if cached_at < cutoff:
            removed_expired += 1
            continue
        compacted = {
            "etag": entry.get("etag", ""),
            "cached_at": cached_at,
            "data": compact_cached_payload(url, entry.get("data")),
        }
        size = len(json.dumps(compacted, ensure_ascii=False).encode("utf-8"))
        if size > DEFAULT_MAX_CACHE_ENTRY_BYTES:
            removed_oversize += 1
            continue
        kept.append((cached_at, url, size, compacted))

    # Keep newest entries first within max_bytes
    kept.sort(key=lambda x: (x[0], -x[2]), reverse=True)
    out: dict = {}
    running_bytes = 2
    for _, url, size, compacted in kept:
        if running_bytes + size + len(url) + 16 > max_bytes:
            removed_evicted += 1
            continue
        out[url] = compacted
        running_bytes += size + len(url) + 16

    stats = {
        "entries_before": len(etag_cache or {}),
        "entries_after": len(out),
        "removed_forbidden": removed_forbidden,
        "removed_expired": removed_expired,
        "removed_oversize": removed_oversize,
        "removed_evicted": removed_evicted,
        "estimated_bytes_after": running_bytes,
    }
    return out, stats


def resolve_github_token() -> tuple[str | None, str]:
    env_token = os.environ.get("GITHUB_TOKEN", "").strip()
    if env_token:
        return env_token, "env:GITHUB_TOKEN"

    try:
        for raw in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if line.startswith("GITHUB_TOKEN="):
                token = line.split("=", 1)[1].strip().strip('"').strip("'")
                if token:
                    return token, "file:.env"
    except (OSError, UnicodeError):
        pass

    gh = shutil.which("gh")
    if not gh:
        brew_paths = (Path.home() / ".homebrew" / "bin", "/opt/homebrew/bin", "/usr/local/bin")
        gh = shutil.which("gh", path=os.pathsep.join(map(str, brew_paths)))
    if gh:
        try:
            result = subprocess.run(
                [gh, "auth", "token", "--hostname", "github.com"],
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip(), "cli:gh"
        except (OSError, subprocess.TimeoutExpired):
            pass

    return None, "none"


def github_token_for_run() -> str | None:
    token, source = resolve_github_token()
    if token:
        print(f"[INFO] 已加载 GitHub 认证（来源：{source}）")
    else:
        print("[WARN] 未找到 GitHub 凭据，将使用匿名额度。可用 gh auth status --hostname github.com 检查本机登录。")
    return token


class GitHubAccessError(RuntimeError):
    def __init__(self, status: str, message: str):
        super().__init__(message)
        self.status = status


def classify_access_error(error: urllib.error.HTTPError) -> GitHubAccessError | None:
    if error.code == 401:
        return GitHubAccessError("failed", "GitHub 认证失败（HTTP 401），请检查 GitHub Token 或 gh CLI 登录。")
    if error.code not in (403, 429):
        return None

    remaining = error.headers.get("X-RateLimit-Remaining")
    retry_after = error.headers.get("Retry-After", "")
    if error.code == 403 and remaining != "0" and not retry_after:
        if b"rate limit" not in error.read(8192).lower():
            return None

    now = datetime.now(timezone.utc)
    reset = error.headers.get("X-RateLimit-Reset", "")
    if retry_after.isdecimal():
        resume_at = now + timedelta(seconds=int(retry_after))
    elif remaining == "0" and reset.isdecimal():
        resume_at = max(now, datetime.fromtimestamp(int(reset), timezone.utc))
    else:
        resume_at = now + timedelta(minutes=1)

    resume_text = resume_at.strftime("%Y-%m-%d %H:%M:%S UTC")
    return GitHubAccessError(
        "degraded_rate_limited",
        f"GitHub API 限流（HTTP {error.code}），已停止本批 GitHub 请求，最早可于 {resume_text} 重试。",
    )


def is_github_api_url(url: str) -> bool:
    target = urlsplit(url)
    return (target.scheme, target.netloc) == GITHUB_API_ORIGIN


class GitHubRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if is_github_api_url(newurl):
            return super().redirect_request(req, fp, code, msg, headers, newurl)
        return None


GITHUB_OPENER = urllib.request.build_opener(GitHubRedirectHandler())


def github_get_json(url: str, token: str | None, etag_cache: dict | None = None):
    if not is_github_api_url(url):
        raise ValueError("Expected a URL on https://api.github.com")

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "github-trend-radar/2.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    cacheable = etag_cache is not None and is_cacheable_github_url(url)
    cached = etag_cache.get(url) if cacheable else None
    if cached and cached.get("etag"):
        headers["If-None-Match"] = cached["etag"]

    req = urllib.request.Request(url, headers=headers)
    for attempt in range(3):
        try:
            with GITHUB_OPENER.open(req, timeout=15) as response:
                body = json.load(response)
                etag = response.headers.get("ETag")
                if etag and cacheable:
                    compacted = compact_cached_payload(url, body)
                    raw_size = len(json.dumps(compacted, ensure_ascii=False).encode("utf-8"))
                    if raw_size <= DEFAULT_MAX_CACHE_ENTRY_BYTES:
                        etag_cache[url] = {
                            "etag": etag,
                            "cached_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                            "data": compacted,
                        }
                return body, False
        except urllib.error.HTTPError as error:
            if error.code == 304 and cached:
                error.close()
                cached["cached_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
                return cached["data"], True
            access_error = classify_access_error(error)
            if access_error:
                error.close()
                raise access_error from None
            raise
        except (OSError, IncompleteRead) as error:
            cause = error.reason if isinstance(error, urllib.error.URLError) else error
            if attempt == 2 or not isinstance(cause, TRANSIENT_CONNECTION_ERRORS):
                raise
            time.sleep(2 ** attempt)
