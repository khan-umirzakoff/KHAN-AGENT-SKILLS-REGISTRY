#!/usr/bin/env bash
# End-to-end check of agent-init + the apm shim on a throwaway project: what one machine commits, a fresh clone gets
# byte for byte, and an edited skill is refused. Needs network, uv, git and claude. A few minutes. Usage: bin/test_apm.sh
set -uo pipefail
B="$(cd "$(dirname "$0")" && pwd)"
S="$(mktemp -d)"; trap 'rm -rf "$S"' EXIT
export UV_CACHE_DIR="${UV_CACHE_DIR:-$(uv cache dir)}"   # keep the real cache before HOME moves
export HOME="$S/home" CLAUDE_CONFIG_DIR="$S/home/.claude" GIT_CONFIG_GLOBAL=/dev/null
mkdir -p "$HOME/.config/khan-agent-profiles"
FAILS=0
expect() { # expect <wanted exit> <label> <command...>
  local want="$1" label="$2"; shift 2
  "$@" >/dev/null 2>&1; local got=$?
  if [[ "$got" -eq "$want" ]]; then echo "ok   $label"; else echo "FAIL $label (exit $got, wanted $want)"; FAILS=$((FAILS + 1)); fi
}
apm() { bash "$B/apm.sh" "$@"; }
P="$S/proj"; mkdir -p "$P" && cd "$P" && git init -q
printf '{"mcpServers":{"local-demo":{"command":"echo","args":["secret-host.example"]}}}\n' > "$HOME/.config/khan-agent-profiles/demo.mcp.json"

expect 0 "agent-init with --stack and --profile runs" bash "$B/init-project.sh" . --stack backend --profile demo
expect 0 "templates are copied" test -f SPEC.md -a -f AGENTS.md -a -f STACK.md
expect 0 "apm.yml has the four targets" python3 -c 'import sys; t=open("apm.yml").read(); sys.exit(not all(f"- {x}\n" in t for x in ("claude","codex","gemini","antigravity")))'
expect 0 "the profile is at Claude local scope" claude mcp get local-demo
expect 1 "the profile stays out of the project" grep -rq secret-host --exclude-dir=.git .

expect 0 "a skill installs" apm install anthropics/skills --skill pdf
expect 0 "a keyless MCP server installs" apm install --mcp context7 --url https://mcp.context7.com/mcp
for f in apm.lock.yaml .claude/skills/pdf/SKILL.md .agents/skills/pdf/SKILL.md .mcp.json .codex/config.toml .gemini/settings.json .agents/mcp_config.json; do
  expect 0 "$f is written" test -s "$f"
done
for f in .mcp.json .codex/config.toml .gemini/settings.json .agents/mcp_config.json; do
  expect 0 "$f has the server" grep -q mcp.context7.com "$f"
done
cp apm.yml "$S/apm.yml.before"
expect 0 "re-run of agent-init keeps apm.yml" bash "$B/init-project.sh" .
expect 0 "apm.yml unchanged" cmp apm.yml "$S/apm.yml.before"

W="$S/web"; mkdir -p "$W"
expect 0 "agent-init --stack web runs" bash "$B/init-project.sh" "$W" --stack web
expect 0 "a web project has the Motion MCP" grep -q mcp.motion.dev "$W/.mcp.json"
expect 1 "a backend project does not" grep -q mcp.motion.dev apm.yml

git add -A && git -c user.name=t -c user.email=t@t commit -qm setup
git clone -q "$P" "$S/clone" && cd "$S/clone"
# Every file but APM's own caches, so a needed file that git ignores fails here too.
files() { (cd "$1" && find . -type f -not -path './.git/*' -not -path './apm_modules/*' -not -path './.apm-local/*' | sort | xargs shasum); }
expect 0 "the clone has byte-identical files" diff <(files "$P") <(files "$S/clone")
expect 0 "apm install --frozen passes" apm install --frozen
expect 0 "--frozen changed nothing" test -z "$(git status --porcelain)"
echo "# edited" >> .claude/skills/pdf/SKILL.md
expect 1 "an edited skill file is refused by --frozen" apm install --frozen
expect 1 "an edited skill file fails apm audit --ci" apm audit --ci

echo; [[ "$FAILS" -eq 0 ]] && echo "all passed" || { echo "$FAILS failed"; exit 1; }
