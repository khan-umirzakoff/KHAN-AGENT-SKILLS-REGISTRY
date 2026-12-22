#!/usr/bin/env bash
# Bootstraps a project directory with curated templates, an APM manifest (apm.yml) and optional local MCP profiles.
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
      copy_tpl "$ROOT_DIR/templates/UI-CATALOG.md" "$TARGET_DIR/UI-CATALOG.md"
      copy_tpl "$ROOT_DIR/templates/components.json" "$TARGET_DIR/components.json"
      ;;
    fullstack)
      copy_tpl "$ROOT_DIR/templates/UI-CATALOG.md" "$TARGET_DIR/UI-CATALOG.md"
      copy_tpl "$ROOT_DIR/templates/BACKEND-CATALOG.md" "$TARGET_DIR/BACKEND-CATALOG.md"
      copy_tpl "$ROOT_DIR/templates/components.json" "$TARGET_DIR/components.json"
      ;;
    mobile)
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

# Skills and keyless MCP servers are added with `apm install`, so every project starts with the manifest.
if [[ -f "$TARGET_DIR/apm.yml" ]]; then
  echo "SKIP (exists): $TARGET_DIR/apm.yml"
elif (cd "$TARGET_DIR" && bash "$SCRIPT_DIR/apm.sh" init --yes --target claude,codex,gemini,antigravity >/dev/null); then
  echo "CREATED: $TARGET_DIR/apm.yml"
else
  echo "NO apm.yml: fix the message above, then run: apm init --yes --target claude,codex,gemini,antigravity"
fi

# Web projects get Motion's free docs and example search: an agent uses a tool it sees and rarely opens a list to find one.
if [[ "$STACK" == "web" || "$STACK" == "fullstack" ]] && [[ -f "$TARGET_DIR/apm.yml" ]] && ! grep -q mcp.motion.dev "$TARGET_DIR/apm.yml"; then
  if (cd "$TARGET_DIR" && bash "$SCRIPT_DIR/apm.sh" install --mcp motion --url https://mcp.motion.dev >/dev/null); then
    echo "ADDED: Motion MCP (animation docs and examples)"
  else
    echo "NO Motion MCP: fix the message above, then run: apm install --mcp motion --url https://mcp.motion.dev"
  fi
fi

if [[ -n "$PROFILES" ]]; then
  python3 - "$TARGET_DIR" "$PROFILES_DIR" "$PROFILES" <<'PY'
import json, shutil, subprocess, sys
from pathlib import Path

target = Path(sys.argv[1])
pdir = Path(sys.argv[2])
names = [x.strip() for x in sys.argv[3].split(",") if x.strip()]
if not shutil.which("claude"):
    sys.exit("claude not found: profiles are attached at Claude Code's local scope")

# Local scope, not .mcp.json: APM commits .mcp.json, and these servers carry hosts and token paths.
attached = []
for name in names:
    pf = pdir / f"{name}.mcp.json"
    if not pf.exists():
        print(f"WARN: profile not found: {pf}", file=sys.stderr)
        continue
    data = json.loads(pf.read_text())
    for k, v in data.get("mcpServers", data).items():
        r = subprocess.run(["claude", "mcp", "add-json", "--scope", "local", k, json.dumps(v)],
                           cwd=target, capture_output=True, text=True)
        if r.returncode == 0 or "already exists" in r.stdout + r.stderr:
            attached.append(k)
        else:
            print(f"NOT ATTACHED: {k} (claude mcp add-json exit {r.returncode})", file=sys.stderr)
print(f"ATTACHED to Claude Code (local scope, {target}): {', '.join(attached) or 'none'}")
if attached:
    # A committed enable-only entry makes Codex refuse to start ("invalid transport") wherever the server is not defined.
    print("Codex has no local project scope: start it with " + " ".join(f"-c mcp_servers.{k}.enabled=true" for k in attached))
PY
fi
