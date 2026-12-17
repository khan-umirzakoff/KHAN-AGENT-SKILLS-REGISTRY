#!/usr/bin/env bash
# Adds the TypeScript gate kit to a project: oxlint (type-aware), secretlint and lefthook hooks, pinned.
# Usage: add-gates.sh [dir] [--ui]    --ui adds the @shadcn/lint design-system rules, the raw-control ban and the
#        component list in UI-CATALOG.md (Tailwind v4 React projects)
# Safe to re-run: files that exist are kept, except that the kit's missing lint rules are merged into .oxlintrc.json.
# Proven by bin/test_add_gates.sh.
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
[[ "$UI" -eq 1 ]] && PKGS+=(@shadcn/lint@0.2.5 oxc-parser@0.163.0)

# Config first: installing lefthook writes a sample lefthook.yml when none exists, and ours would then be skipped.
copy() {  # copy <kit file> <target>; an existing file is the project's own and stays
  if [[ -f "$2" ]]; then echo "KEPT (exists): $2 (compare with $KIT/$1)"; else cp "$KIT/$1" "$2"; echo "ADDED: $2"; fi
}
OXKIT=oxlintrc.json; [[ "$UI" -eq 1 ]] && OXKIT=oxlintrc.ui.json
if [[ -f .oxlintrc.json ]]; then
  # An older project gets the rules the kit gained since; its own rules and overrides win. New hits are suppressed below.
  python3 - "$KIT/$OXKIT" <<'PY'
import json, sys
kit = json.load(open(sys.argv[1]))
try:
    p = json.load(open(".oxlintrc.json"))
except ValueError:
    print(f"KEPT .oxlintrc.json: not plain JSON (comments?), so nothing merged: compare it with {sys.argv[1]}")
    sys.exit(0)
added = []
for key in ("plugins", "jsPlugins"):
    have = p.get(key, ["typescript", "unicorn", "oxc"] if key == "plugins" else [])  # oxlint's defaults when absent
    new = [x for x in kit.get(key, []) if x not in have]
    if new:
        p[key] = have + new; added += [f"{key} {x}" for x in new]
for key in ("options", "categories", "rules"):
    for k, v in kit.get(key, {}).items():
        if k not in p.setdefault(key, {}):
            p[key][k] = v; added.append(f"{key} {k}")
for o in kit.get("overrides", []):
    mine = next((m for m in p.setdefault("overrides", []) if sorted(m.get("files", [])) == sorted(o["files"])), None)
    if mine is None:
        p["overrides"].append(o); added.append(f"override {o['files']}")
        continue
    for k, v in o["rules"].items():
        if k not in mine.setdefault("rules", {}):
            mine["rules"][k] = v; added.append(f"override {o['files']} {k}")
if added:
    open(".oxlintrc.json", "w").write(json.dumps(p, indent=2, ensure_ascii=False) + "\n")
    print("MERGED into .oxlintrc.json (set a rule to \"off\" to opt out):\n  " + "\n  ".join(added))
else:
    print("KEPT .oxlintrc.json: it has every kit rule")
PY
else cp "$KIT/$OXKIT" .oxlintrc.json; echo "ADDED: .oxlintrc.json"; fi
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
if [[ "$UI" -eq 1 ]]; then
  mkdir -p scripts && copy ui-catalog.mjs scripts/ui-catalog.mjs
  node scripts/ui-catalog.mjs && echo "UI-CATALOG.md: section 0 lists our own components (from their JSDoc)"
  # shortcut: inserts under the kit's own "pre-commit: jobs:" lines; a hand-shaped lefthook.yml gets the job by hand.
  python3 - <<'PY'
t = open("lefthook.yml").read()
anchor = "pre-commit:\n  jobs:\n"
job = "    - name: ui catalog is current\n      run: node scripts/ui-catalog.mjs --check\n"
if "ui-catalog.mjs" in t:
    pass
elif anchor in t:
    open("lefthook.yml", "w").write(t.replace(anchor, anchor + job, 1)); print("ADDED: lefthook pre-commit job 'ui catalog is current'")
else:
    print("ADD BY HAND to lefthook.yml pre-commit jobs:\n" + job)
PY
fi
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
