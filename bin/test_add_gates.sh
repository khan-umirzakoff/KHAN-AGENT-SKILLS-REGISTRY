#!/usr/bin/env bash
# End-to-end check of add-gates.sh on throwaway projects: planted violations must be refused, clean work must pass.
# Needs network (installs the pinned packages) and bun, npm, git. About a minute. Usage: bin/test_add_gates.sh
set -uo pipefail
G="$(cd "$(dirname "$0")" && pwd)/add-gates.sh"
S="$(mktemp -d)"; trap 'rm -rf "$S"' EXIT
FAILS=0
expect() { # expect <wanted exit> <label> <command...>
  local want="$1" label="$2"; shift 2
  "$@" >/dev/null 2>&1; local got=$?
  if [[ "$got" -eq "$want" ]]; then echo "ok   $label"; else echo "FAIL $label (exit $got, wanted $want)"; FAILS=$((FAILS + 1)); fi
}
mk() {
  mkdir -p "$S/$1/src" && cd "$S/$1" && git init -q
  printf '{ "name": "%s", "private": true, "type": "module" }\n' "$1" > package.json
  printf '{ "compilerOptions": { "target": "ES2022", "module": "ESNext", "moduleResolution": "Bundler", "strict": true, "noEmit": true, "skipLibCheck": true, "jsx": "react-jsx" }, "include": ["src"] }\n' > tsconfig.json
  printf 'node_modules\n' > .gitignore
  printf 'export async function save(n: number): Promise<number> {\n  return n + 1;\n}\n' > src/ok.ts
}
commit() { git add -A && git -c user.name=t -c user.email=t@t commit -q -m "$1"; }
unstage() { git rm -q --cached "$1" && rm "$1"; }
SWALLOW='export function swallow(): void {\n  try { JSON.parse("{"); } catch {}\n}\n'
TOKEN="ghp_$(printf 'R4nd0mT0k3nV4lu3F0rT3st1ngPurp0s3s01' | cut -c1-36)"   # token-shaped, not a real one

mkdir "$S/none" && cd "$S/none" && git init -q
expect 1 "no package.json is refused" bash "$G"

mk fresh; expect 0 "fresh bun project installs" bash "$G"
expect 0 "clean commit passes" commit clean
printf 'import { save } from "./ok";\nexport function forgot(): void {\n  save(1);\n}\n' > src/bad.ts
expect 1 "forgotten await is refused" commit bad; unstage src/bad.ts
printf "$SWALLOW" > src/bad.ts
expect 1 "swallowed error is refused" commit bad; unstage src/bad.ts
printf 'import { b } from "./b";\nexport const a = (): number => b();\n' > src/a.ts; printf 'import { a } from "./a";\nexport const b = (): number => a();\n' > src/b.ts
expect 1 "circular import is refused" commit cycle; unstage src/a.ts; unstage src/b.ts
printf 'export const token = "%s";\n' "$TOKEN" > src/leak.ts
expect 1 "secret is refused" commit leak; unstage src/leak.ts
git init -q --bare "$S/remote.git" && git remote add origin "$S/remote.git"
expect 0 "clean push passes" git push -q origin HEAD
printf 'export const n: number = "text";\n' > src/typeerr.ts; commit typeerr >/dev/null 2>&1
expect 1 "push with a type error is refused" git push -q origin HEAD
expect 0 "re-run keeps the project's files" bash "$G"

mk old; printf "$SWALLOW" > src/legacy.ts
npm install -D --silent typescript >/dev/null 2>&1; npm pkg set scripts.prepare="echo hi" >/dev/null
commit base >/dev/null 2>&1
expect 0 "existing npm project installs" bash "$G"
expect 0 "old violation is recorded, commit passes" commit adopt
printf "\n${SWALLOW/swallow/swallow2}" >> src/legacy.ts
expect 1 "new violation in old file is refused" commit new
expect 0 "an existing prepare script is kept" grep -q '"prepare": "echo hi && lefthook install"' package.json

mk ui; bun add -d --exact tailwindcss@4 react @types/react >/dev/null 2>&1
printf '@import "tailwindcss";\n@theme { --color-brand: oklch(0.6 0.2 250); }\n' > src/styles.css
printf 'export function Good() {\n  return <div className="bg-brand p-4 flex">ok</div>;\n}\n' > src/good.tsx
expect 0 "ui project installs" bash "$G" --ui
expect 0 "token-based component passes" commit good
printf 'export function Raw() {\n  return <div className="bg-[#ff0000]" style={{ color: "red" }}>x</div>;\n}\n' > src/bad.tsx
expect 1 "raw colour and inline style are refused" commit bad; unstage src/bad.tsx
BUTTON='export function Pill() {\n  return <button type="button">x</button>;\n}\n'
printf "$BUTTON" > src/pill.tsx
expect 1 "raw <button> outside components/ui is refused" commit pill; unstage src/pill.tsx
printf 'export function Chip() {\n  return <div role="button" aria-pressed="true">x</div>;\n}\n' > src/chip.tsx
expect 1 "hand-rolled ARIA toggle is refused" commit chip; unstage src/chip.tsx
mkdir -p src/components/ui
printf "/** Every clickable action. */\n${BUTTON/Pill/Button}" > src/components/ui/button.tsx
expect 1 "new component with a stale UI-CATALOG.md is refused" commit button
node scripts/ui-catalog.mjs
expect 0 "component list names it with its JSDoc" grep -q 'Button`, `src/components/ui/button.tsx`: Every clickable action.' UI-CATALOG.md
expect 0 "raw <button> inside components/ui passes once the list is current" commit button

# An older UI project: its config predates the raw-control ban and has a rule and an override of its own.
mk oldui; bun add -d --exact tailwindcss@4 react @types/react >/dev/null 2>&1
python3 - "$(dirname "$G")/../templates/gates-typescript/oxlintrc.ui.json" <<'PY'
import json, sys
c = json.load(open(sys.argv[1]))
c["plugins"].remove("react"); del c["rules"]["react/forbid-elements"]; del c["rules"]["react/forbid-dom-props"]; c["overrides"].pop()
c["rules"]["eqeqeq"] = "error"; c["overrides"][0]["rules"]["eqeqeq"] = "off"
json.dump(c, open(".oxlintrc.json", "w"), indent=2)
PY
printf "$BUTTON" > src/legacy.tsx; commit base >/dev/null 2>&1
expect 0 "old ui project installs" bash "$G" --ui
expect 0 "the ban is merged into its config" grep -q '"react/forbid-elements"' .oxlintrc.json
expect 0 "its own rule and override stay" python3 -c 'import json; c=json.load(open(".oxlintrc.json")); assert c["rules"]["eqeqeq"] == "error" and c["overrides"][0]["rules"]["eqeqeq"] == "off"'
expect 0 "its old raw <button> is recorded" grep -q 'react/forbid-elements' oxlint-suppressions.json
expect 0 "old hits recorded, commit passes" commit adopt
cp .oxlintrc.json "$S/before.json"
expect 0 "a second run adds nothing" bash -c "bash '$G' --ui | grep -q 'KEPT .oxlintrc.json: it has every kit rule' && cmp -s .oxlintrc.json '$S/before.json'"
printf "${BUTTON/Pill/Pill2}" > src/fresh.tsx
expect 1 "a new raw <button> is refused" commit fresh

echo; [[ "$FAILS" -eq 0 ]] && echo "all passed" || { echo "$FAILS failed"; exit 1; }
