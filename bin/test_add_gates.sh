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
expect 1 "raw colour and inline style are refused" commit bad

echo; [[ "$FAILS" -eq 0 ]] && echo "all passed" || { echo "$FAILS failed"; exit 1; }
