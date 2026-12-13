#!/usr/bin/env bash
# Adds the TypeScript gate kit to a project: oxlint (type-aware), secretlint and lefthook hooks, pinned.
# Usage: add-gates.sh [dir] [--ui]    --ui adds the @shadcn/lint design-system rules (Tailwind v4 projects)
# Safe to re-run: config files that exist are kept. Proven on a fresh project with planted violations (2026-12-13).
set -euo pipefail

REAL_SCRIPT="$(python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "${BASH_SOURCE[0]}")"
KIT="$(cd "$(dirname "$REAL_SCRIPT")/../templates/gates-typescript" && pwd)"
# Pins from npm on 2026-12-13; Renovate in the project moves them from here.
PKGS=(oxlint@1.97.0 oxlint-tsgolint@7.0.2009 lefthook@2.3.2 secretlint@14.1.0 @secretlint/secretlint-rule-preset-recommend@13.1.0)

DIR="."; UI=0
for arg in "$@"; do
  case "$arg" in
    --ui) UI=1 ;;
    -h|--help) sed -n '2,4p' "$REAL_SCRIPT"; exit 0 ;;
    *) DIR="$arg" ;;
  esac
done
cd "$DIR"
[[ -f package.json ]] || { echo "No package.json in $PWD: scaffold the project first, then run add-gates." >&2; exit 1; }
git rev-parse --git-dir >/dev/null 2>&1 || { echo "$PWD is not a git repository: the hooks need one (git init)." >&2; exit 1; }
[[ "$UI" -eq 1 ]] && PKGS+=(@shadcn/lint@0.2.5)

# Config first: installing lefthook writes a sample lefthook.yml when none exists, and ours would then be skipped.
copy() {  # copy <kit file> <target>; an existing file is the project's own and stays
  if [[ -f "$2" ]]; then echo "KEPT (exists): $2 (compare with $KIT/$1)"; else cp "$KIT/$1" "$2"; echo "ADDED: $2"; fi
}
if [[ "$UI" -eq 1 ]]; then copy oxlintrc.ui.json .oxlintrc.json; else copy oxlintrc.json .oxlintrc.json; fi
copy lefthook.yml lefthook.yml
copy secretlintrc.json .secretlintrc.json
copy secretlintignore .secretlintignore

if [[ -f pnpm-lock.yaml ]]; then
  WS=(); [[ -f pnpm-workspace.yaml ]] && WS=(-w)
  pnpm add -D --save-exact ${WS[@]+"${WS[@]}"} "${PKGS[@]}"
elif [[ -f yarn.lock ]]; then yarn add -D --exact "${PKGS[@]}"
elif [[ -f package-lock.json ]]; then npm install -D --save-exact "${PKGS[@]}"
else bun add -d --exact "${PKGS[@]}"
fi

# `prepare` installs the hooks on every fresh clone, so nobody runs a setup step by hand.
python3 - <<'PY'
import json
p = json.load(open("package.json"))
s = p.setdefault("scripts", {})
s.setdefault("lint", "oxlint --quiet --type-check")
if "lefthook install" not in s.get("prepare", ""):
    s["prepare"] = (s["prepare"] + " && " if s.get("prepare") else "") + "lefthook install"
json.dump(p, open("package.json", "w"), indent=2, ensure_ascii=False)
open("package.json", "a").write("\n")
PY
node_modules/.bin/lefthook install

# Old code: record what already fails, so the gate stops only what is new.
if ! node_modules/.bin/oxlint --quiet >/dev/null 2>&1; then
  node_modules/.bin/oxlint --quiet --suppress-all >/dev/null 2>&1 || true
  echo "Existing lint violations recorded in oxlint-suppressions.json. Fix them over time (oxlint --quiet --prune-suppressions); never add new entries."
fi
if node_modules/.bin/oxlint --quiet --type-check >/dev/null 2>&1; then
  echo "Gates installed: commits and pushes are checked from now on."
else
  echo "Gates installed, but the full check fails now (type errors, or no tsconfig.json yet): the pre-push hook refuses a push until the lint script passes."
fi
