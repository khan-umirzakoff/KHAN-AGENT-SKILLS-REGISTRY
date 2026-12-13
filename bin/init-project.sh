#!/usr/bin/env bash
# Bootstraps a project directory with curated templates and optional local MCP profiles.
# With --stack and a package.json present it also runs add-gates.sh (lint, secret scan, hooks).
# Usage: init-project.sh [target_dir] [--stack web|fullstack|mobile|backend|cloudflare] [--profile coolify,coolify-uz,glitchtip,mobile,telegram,design,reverse,cloudflare] [--force]
set -euo pipefail

REAL_SCRIPT="$(python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "${BASH_SOURCE[0]}")"
SCRIPT_DIR="$(cd "$(dirname "$REAL_SCRIPT")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
PROFILES_DIR="$HOME/.config/khan-agent-profiles"

TARGET_DIR="."
STACK=""
PROFILES=""
FORCE=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --stack)
      STACK="${2:-}"
      shift 2
      ;;
    --profile|--profiles)
      PROFILES="${2:-}"
      shift 2
      ;;
    --force)
      FORCE=1
      shift
      ;;
    -h|--help)
      echo "Usage: $0 [target_dir] [--stack web|fullstack|mobile|backend|cloudflare] [--profile coolify,coolify-uz,glitchtip,mobile,telegram,design,reverse,cloudflare] [--force]"
      exit 0
      ;;
    *)
      TARGET_DIR="$1"
      shift
      ;;
  esac
done

mkdir -p "$TARGET_DIR"
TARGET_DIR="$(cd "$TARGET_DIR" && pwd)"

copy_tpl() {
  local src="$1"
  local dst="$2"
  if [[ -f "$dst" && "$FORCE" -eq 0 ]]; then
    echo "SKIP (exists): $dst"
    return 0
  fi
  cp "$src" "$dst"
  echo "COPIED: $dst"
}

if [[ -n "$STACK" ]]; then
  copy_tpl "$ROOT_DIR/templates/SPEC.md" "$TARGET_DIR/SPEC.md"
  copy_tpl "$ROOT_DIR/templates/project-AGENTS.md" "$TARGET_DIR/AGENTS.md"
  case "$STACK" in
    web)
      copy_tpl "$ROOT_DIR/templates/DESIGN.md" "$TARGET_DIR/DESIGN.md"
      copy_tpl "$ROOT_DIR/templates/UI-CATALOG.md" "$TARGET_DIR/UI-CATALOG.md"
      copy_tpl "$ROOT_DIR/templates/components.json" "$TARGET_DIR/components.json"
      ;;
    fullstack)
      copy_tpl "$ROOT_DIR/templates/DESIGN.md" "$TARGET_DIR/DESIGN.md"
      copy_tpl "$ROOT_DIR/templates/UI-CATALOG.md" "$TARGET_DIR/UI-CATALOG.md"
      copy_tpl "$ROOT_DIR/templates/BACKEND-CATALOG.md" "$TARGET_DIR/BACKEND-CATALOG.md"
      copy_tpl "$ROOT_DIR/templates/components.json" "$TARGET_DIR/components.json"
      ;;
    mobile)
      copy_tpl "$ROOT_DIR/templates/DESIGN.md" "$TARGET_DIR/DESIGN.md"
      copy_tpl "$ROOT_DIR/stacks/mobile-expo.md" "$TARGET_DIR/STACK.md"
      ;;
    backend)
      copy_tpl "$ROOT_DIR/templates/BACKEND-CATALOG.md" "$TARGET_DIR/BACKEND-CATALOG.md"
      copy_tpl "$ROOT_DIR/stacks/backend-api.md" "$TARGET_DIR/STACK.md"
      ;;
    cloudflare)
      copy_tpl "$ROOT_DIR/templates/BACKEND-CATALOG.md" "$TARGET_DIR/BACKEND-CATALOG.md"
      copy_tpl "$ROOT_DIR/stacks/cloudflare.md" "$TARGET_DIR/STACK.md"
      ;;
    *)
      echo "Unknown stack: $STACK (expected web|fullstack|mobile|backend|cloudflare)" >&2
      exit 1
      ;;
  esac
  # The lint, secret and hook gates, when the project is already scaffolded (a JS/TS project in git).
  if [[ -f "$TARGET_DIR/package.json" ]]; then
    UI_FLAG=(); [[ "$STACK" == "web" || "$STACK" == "fullstack" ]] && UI_FLAG=(--ui)
    bash "$SCRIPT_DIR/add-gates.sh" "$TARGET_DIR" ${UI_FLAG[@]+"${UI_FLAG[@]}"} || echo "GATES NOT INSTALLED: fix the message above, then run add-gates $TARGET_DIR"
  else
    echo "NO GATES YET: no package.json here. After scaffolding a TypeScript project run: add-gates $TARGET_DIR"
  fi
fi

if [[ -n "$PROFILES" ]]; then
  python3 - "$TARGET_DIR" "$PROFILES_DIR" "$PROFILES" <<'PY'
import json, sys
from pathlib import Path

target = Path(sys.argv[1])
pdir = Path(sys.argv[2])
names = [x.strip() for x in sys.argv[3].split(",") if x.strip()]

mcp_file = target / ".mcp.json"
merged = {"mcpServers": {}}
if mcp_file.exists():
    try:
        existing = json.loads(mcp_file.read_text())
        if isinstance(existing, dict) and isinstance(existing.get("mcpServers"), dict):
            merged = existing
    except Exception:
        pass

attached = []
for name in names:
    pf = pdir / f"{name}.mcp.json"
    if not pf.exists():
        print(f"WARN: profile not found: {pf}", file=sys.stderr)
        continue
    data = json.loads(pf.read_text())
    servers = data.get("mcpServers", data)
    for k, v in servers.items():
        merged["mcpServers"][k] = v
        attached.append(k)

mcp_file.write_text(json.dumps(merged, indent=2) + "\n")
print(f"ATTACHED MCP servers to {mcp_file}: {', '.join(attached) if attached else 'none'}")

# Also enable matching servers for Codex in <repo>/.codex/config.toml
codex_dir = target / ".codex"
if attached and codex_dir.is_file():
    print(f"SKIP Codex config: {codex_dir} is a file, not a folder", file=sys.stderr)
elif attached:
    codex_dir.mkdir(exist_ok=True)
    codex_cfg = codex_dir / "config.toml"
    existing_toml = codex_cfg.read_text() if codex_cfg.exists() else ""
    additions = []
    for k in attached:
        sec = f"[mcp_servers.{k}]"
        if sec not in existing_toml:
            srv = merged["mcpServers"][k]
            if k == "cloudflare" and "url" in srv:
                additions.append(f'{sec}\nurl = "{srv["url"]}"\nenabled = true\n')
            else:
                additions.append(f"{sec}\nenabled = true\n")
    if additions:
        with codex_cfg.open("a") as f:
            if existing_toml and not existing_toml.endswith("\n"):
                f.write("\n")
            f.write("\n".join(additions))
        print(f"ENABLED in Codex project config: {codex_cfg}")

# Ensure .mcp.json and .codex/config.toml are excluded from git so local tokens/hosts never get committed
git_exclude = target / ".git" / "info" / "exclude"
if git_exclude.parent.exists():
    cur_lines = git_exclude.read_text().splitlines() if git_exclude.exists() else []
    to_add = [pat for pat in [".mcp.json", ".codex/config.toml"] if pat not in cur_lines]
    if to_add:
        with git_exclude.open("a") as f:
            if cur_lines:
                f.write("\n")
            for pat in to_add:
                f.write(pat + "\n")
        print(f"GIT EXCLUDED: {', '.join(to_add)} via {git_exclude}")
PY
fi
