#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""agent_scan.py — 扫本机所有 AI agent（不只 pi），并列出主流但没装的。

用法：
    py -X utf8 D:\\PI\\scripts\\agent_scan.py           # 扫一遍，终端出表
    py -X utf8 D:\\PI\\scripts\\agent_scan.py --json    # 只出 JSON

输出：D:\\PI\\output\\agents.json（看板会读它）
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import board_config as _cfg  # noqa: E402

HOME = Path.home()
OUT = _cfg.AGENTS_JSON

# name, 命令行名, 版本参数, 会话/数据目录（可多个）
REGISTRY = [
    ("pi", "pi", ["--version"], [HOME / ".pi/agent/sessions"]),
    ("Claude Code", "claude", ["--version"], [HOME / ".claude/projects"]),
    ("Codex", "codex", ["--version"], [HOME / ".codex/sessions", HOME / ".codex/archived_sessions"]),
    ("Gemini CLI", "gemini", ["--version"], [HOME / ".gemini"]),
    ("Antigravity", None, [], [HOME / ".gemini/antigravity", HOME / "AppData/Local/antigravity",
                               HOME / "AppData/Roaming/Antigravity"]),
    ("OpenCode", "opencode", ["--version"], [HOME / ".local/share/opencode", HOME / ".config/opencode"]),
    ("Continue", "continue", ["--version"], []),
    ("Trae CN", None, [], [HOME / "AppData/Roaming/Trae CN", HOME / "AppData/Programs/Trae CN"]),
    ("TRAE SOLO CN", None, [], [HOME / "AppData/Roaming/TRAE SOLO CN"]),
    ("Rea Agents", "rea", ["--help"], [HOME / ".agents"]),
    ("Hypit", "hypit", ["--help"], []),
    # 主流但本机大概率没有的
    ("Cursor", "cursor", ["--version"], [HOME / "AppData/Roaming/Cursor"]),
    ("Windsurf", "windsurf", ["--version"], [HOME / "AppData/Roaming/Windsurf"]),
    ("GitHub Copilot CLI", "copilot", ["--version"], [HOME / ".copilot"]),
    ("Aider", "aider", ["--version"], [HOME / ".aider"]),
    ("Cline", "cline", ["--version"], [HOME / ".cline"]),
    ("Goose", "goose", ["--version"], [HOME / ".config/goose"]),
    ("Qwen Code", "qwen", ["--version"], [HOME / ".qwen"]),
    ("Crush", "crush", ["--version"], [HOME / ".config/crush"]),
    ("Amp", "amp", ["--version"], [HOME / ".config/amp"]),
    ("Kimi CLI", "kimi", ["--version"], [HOME / ".kimi"]),
    ("Droid", "droid", ["--version"], [HOME / ".factory"]),
    ("OpenHands", "openhands", ["--version"], [HOME / ".openhands"]),
]

SKIP_DIRS = {"node_modules", "cache", "Cache", "logs", "tmp", "backups"}


def newest(root: Path) -> tuple[datetime | None, int]:
    """返回（最近修改时间, 最近 7 天文件数）"""
    if not root.exists():
        return None, 0
    cutoff = datetime.now() - timedelta(days=7)
    latest, recent = None, 0
    try:
        for p in root.rglob("*"):
            if not p.is_file():
                continue
            if any(part in SKIP_DIRS for part in p.parts):
                continue
            try:
                m = datetime.fromtimestamp(p.stat().st_mtime)
            except OSError:
                continue
            if latest is None or m > latest:
                latest = m
            if m > cutoff:
                recent += 1
    except Exception:
        pass
    return latest, recent


def version(cmd: str, args: list[str]) -> str:
    exe = shutil.which(cmd)
    if not exe:
        return ""
    try:
        if exe.lower().endswith((".cmd", ".bat")):
            r = subprocess.run(' '.join([f'"{exe}"'] + args), shell=True, capture_output=True, timeout=8)
        else:
            r = subprocess.run([exe] + args, capture_output=True, timeout=8)
        txt = (r.stdout or r.stderr).decode("utf-8", "replace").strip().splitlines()
        return txt[0][:44] if txt else ""
    except Exception:
        return ""


def scan() -> dict:
    rows = []
    for name, cmd, vargs, dirs in REGISTRY:
        path = shutil.which(cmd) if cmd else None
        dirs_found = [str(d) for d in dirs if d.exists()]
        installed = bool(path) or bool(dirs_found)
        ver = version(cmd, vargs) if path and vargs else ""
        latest, recent = None, 0
        for d in dirs:
            m, n = newest(d)
            recent += n
            if m and (latest is None or m > latest):
                latest = m
        rows.append({
            "name": name,
            "installed": installed,
            "path": path or "",
            "version": ver,
            "data_dirs": dirs_found,
            "last_active": latest.strftime("%Y-%m-%d %H:%M") if latest else "",
            "files_7d": recent,
        })
    rows.sort(key=lambda r: (not r["installed"], r["last_active"] or "", r["name"]))
    return {"updated": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "installed": sum(1 for r in rows if r["installed"]), "total": len(rows), "agents": rows}


def main() -> int:
    d = scan()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    if "--json" in sys.argv:
        print(json.dumps(d, ensure_ascii=False, indent=1))
        return 0
    print(f"本机 AI agent 扫描 {d['updated']}：装了 {d['installed']} / 共 {d['total']}")
    print(f"{'状态':<4} {'名字':<20} {'最近活动':<17} {'7天文件':>6}  版本")
    for r in d["agents"]:
        flag = "✅" if r["installed"] else "—"
        print(f"{flag:<4} {r['name']:<20} {(r['last_active'] or '-'):<17} {r['files_7d']:>6}  {r['version'][:30]}")
    print(f"\nJSON → {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
