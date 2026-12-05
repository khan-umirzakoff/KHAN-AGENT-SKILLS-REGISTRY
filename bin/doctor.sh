#!/usr/bin/env bash
# Anti-rot watchdog for AGENT-SKILLS-REGISTRY.
# Checks CLI versions, Code Mode / Tool Search flags, skill bloat, broken symlinks,
# upstream skill updates, shadcn registry health, and aging rules (>180 days).
set -euo pipefail

REAL_SCRIPT="$(python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "${BASH_SOURCE[0]}")"
SCRIPT_DIR="$(cd "$(dirname "$REAL_SCRIPT")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "============================================================"
echo " AGENT-SKILLS-REGISTRY DOCTOR — $(date '+%Y-%m-%d %H:%M:%S')"
echo "============================================================"

echo ""
echo "[1] CLI Versions"
for bin in claude codex bun gh; do
  if command -v "$bin" >/dev/null 2>&1; then
    ver="$("$bin" --version 2>&1 | head -n1)"
    printf "  %-8s %s\n" "$bin:" "$ver"
  else
    printf "  %-8s MISSING\n" "$bin:"
  fi
done

echo ""
echo "[2] MCP Optimization (Tool Search + Code Mode)"
python3 - <<'PY'
import json, re
from pathlib import Path
p = Path.home() / ".claude/settings.json"
if p.exists():
    d = json.loads(p.read_text())
    env = d.get("env") or {}
    ts = env.get("ENABLE_TOOL_SEARCH", "unset (default auto)")
    cm = env.get("CLAUDE_CODE_EXPERIMENTAL_CODE_MODE", "unset")
    plugins = [k for k, v in (d.get("enabledPlugins") or {}).items() if v]
    print(f"  Claude ENABLE_TOOL_SEARCH:               {ts}")
    print(f"  Claude CLAUDE_CODE_EXPERIMENTAL_CODE_MODE: {cm}")
    print(f"  Claude enabled plugins:                  {', '.join(plugins)}")
ct = Path.home() / ".codex/config.toml"
if ct.exists():
    txt = ct.read_text(errors="ignore")
    m = re.search(r'^code_mode\s*=\s*(true|false)', txt, re.M)
    print(f"  Codex features.code_mode:                {m.group(1) if m else 'default (false)'}")
PY

echo ""
echo "[3] Global Skill Counts & Broken Symlinks"
python3 - <<'PY'
import os
from pathlib import Path
for label, p in [
    ("~/.agents/skills", Path.home()/".agents/skills"),
    ("~/.claude/skills", Path.home()/".claude/skills"),
    ("~/.codex/skills", Path.home()/".codex/skills"),
    ("~/.gemini/config/skills", Path.home()/".gemini/config/skills"),
]:
    if not p.exists():
        print(f"  {label:25s} MISSING")
        continue
    items = [e for e in p.iterdir() if not e.name.startswith(".")]
    broken = [e.name for e in items if e.is_symlink() and not e.exists()]
    print(f"  {label:25s} {len(items):3d} skills | broken symlinks: {len(broken)} {broken if broken else ''}")
PY

echo ""
echo "[4] Global MCP Server Counts (Target: <= 9 Core)"
python3 - <<'PY'
import json, re
from pathlib import Path

cj = Path.home() / ".claude.json"
if cj.exists():
    mcps = sorted((json.loads(cj.read_text()).get("mcpServers") or {}).keys())
    print(f"  Claude (~/.claude.json):  {len(mcps):2d} -> {', '.join(mcps)}")

ct = Path.home() / ".codex/config.toml"
if ct.exists():
    txt = ct.read_text(errors="ignore")
    enabled, disabled = [], []
    cur = None
    is_dis = False
    for line in txt.splitlines():
        m = re.match(r'^\[mcp_servers\.([^\.\]]+)\]\s*$', line.strip())
        if m:
            if cur:
                (disabled if is_dis else enabled).append(cur)
            cur = m.group(1)
            is_dis = False
        elif cur and re.match(r'^\[', line.strip()) and not line.strip().startswith(f"[mcp_servers.{cur}."):
            (disabled if is_dis else enabled).append(cur)
            cur = None
        elif cur and re.match(r'^enabled\s*=\s*false', line.strip()):
            is_dis = True
    if cur:
        (disabled if is_dis else enabled).append(cur)
    print(f"  Codex active:             {len(enabled):2d} -> {', '.join(sorted(enabled))}")
    print(f"  Codex disabled (profiled):{len(disabled):2d} -> {', '.join(sorted(disabled))}")

pdir = Path.home() / ".config/khan-agent-profiles"
if pdir.exists():
    profs = sorted(f.name.replace(".mcp.json", "") for f in pdir.glob("*.mcp.json"))
    print(f"  Local MCP profiles:       {len(profs):2d} -> {', '.join(profs)}")
PY

echo ""
echo "[5] Aging Rules Check (>180 days since owner date)"
python3 - "$ROOT_DIR/global/rules" <<'PY'
import re, sys
from datetime import date
from pathlib import Path

today = date.today()
rdir = Path(sys.argv[1])
found = 0
for f in sorted(rdir.glob("*.md")):
    for i, line in enumerate(f.read_text().splitlines(), 1):
        for m in re.finditer(r'owner,\s*(\d{4}-\d{2}-\d{2})', line):
            y, mo, d = map(int, m.group(1).split("-"))
            age = (today - date(y, mo, d)).days
            if age > 180:
                print(f"  REVIEW ({age}d old): {f.name}:{i} -> {line.strip()[:90]}")
                found += 1
if not found:
    print("  All dated owner rules are fresh (<= 180 days).")
PY

echo ""
echo "[6] Approved Shadcn Registries Live Health"
python3 - "$ROOT_DIR/templates/components.json" <<'PY'
import json, sys, urllib.request
from pathlib import Path

regs = json.loads(Path(sys.argv[1]).read_text()).get("registries", {})
try:
    req = urllib.request.Request("https://ui.shadcn.com/r/registries.json", headers={"User-Agent": "curl/8.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        directory = {item.get("name"): item for item in json.loads(resp.read().decode())}
    unhealthy = []
    ok = 0
    for ns in sorted(regs):
        entry = directory.get(ns)
        if not entry:
            print(f"  CUSTOM/DIRECT: {ns}")
            continue
        st = (entry.get("health") or {}).get("status", "unknown")
        sc = (entry.get("health") or {}).get("score", 0)
        if st == "healthy":
            ok += 1
        else:
            unhealthy.append(f"{ns} ({st}, score={sc:.1f})")
    print(f"  Directory healthy: {ok} | Warnings: {len(unhealthy)}")
    for u in unhealthy:
        print(f"    WARN: {u}")
except Exception as e:
    print(f"  Skipped live check (network/offline): {e}")
PY

echo ""
echo "[7] Upstream Skill Updates (npx skills check)"
if command -v npx >/dev/null 2>&1; then
  npx -y skills check 2>&1 | sed 's/^/  /' | head -n 40 || true
else
  echo "  npx not found"
fi

echo ""
echo "[8] Manifest Drift (what setup-machine.py would still change here)"
"$ROOT_DIR/bin/setup-machine.py" 2>&1 | sed 's/^/  /' || true

echo ""
echo "Tip: Inside Claude Code, also run '/doctor prompt-audit' and '/skill-doctor' monthly."
