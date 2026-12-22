#!/usr/bin/env bash
# Two fake laptops, fake keys and a local repository: bash bin/test_sync_keys.sh
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d "$HOME/.cache/sync-keys-test.XXXX")"; trap 'rm -rf "$T"' EXIT
export AGENT_KEYS_REPO="$T/repo.git" GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
unset XDG_CONFIG_HOME XDG_DATA_HOME XDG_CACHE_HOME
on() { local m=$1; shift; HOME="$T/$m" "$@"; }
sync() { on "$1" bash "$here/sync-keys.sh" "${@:2}"; }
expect() { local got; got="$(cat "$T/$1/$2")"; [[ "$got" == "$3" ]] && echo "ok   $4" || { echo "FAIL $4: $got"; exit 1; }; }
pub() { sed -n 's/^# public key: //p' "$1"; }

for m in a b; do mkdir -p "$T/$m/.config/chezmoi"; chezmoi age-keygen --output="$T/$m/.config/chezmoi/key.txt" 2>/dev/null; done
git init -q --bare -b main "$T/repo.git"
seed="$T/seed"; git clone -q "$T/repo.git" "$seed" 2>/dev/null; git -C "$seed" checkout -q -B main
bash "$here/sync-keys.sh" template "$(pub "$T/a/.config/chezmoi/key.txt")" "$(pub "$T/b/.config/chezmoi/key.txt")" >"$seed/.chezmoi.toml.tmpl"
printf '*.age binary\n' >"$seed/.gitattributes"; printf 'README.md\n' >"$seed/.chezmoiignore"; echo "# Keys" >"$seed/README.md"
git -C "$seed" add -A; git -C "$seed" commit -qm start; git -C "$seed" push -q origin main

coolify=.local/share/coolify-mcp/credentials/de-token; relay=.config/khan-agent-profiles/new.secret
mkdir -p "$T/a/$(dirname $coolify)" {"$T/a","$T/b"}/.config/khan-agent-profiles "$T/b/$(dirname $coolify)"
echo fake-key-one >"$T/a/$coolify"; echo fake-key-stale >"$T/b/$coolify"; echo mac >"$T/a/.config/khan-agent-profiles/telegram.mcp.json"
sync a join; sync a
sync b join; expect b $coolify fake-key-one "joining takes the shared key over a stale one"
[[ "$(stat -c %a "$T/b/$coolify" 2>/dev/null || stat -f %Lp "$T/b/$coolify")" == 600 ]] && echo "ok   only the owner can read it"
[[ ! -e "$T/b/README.md" && ! -e "$T/b/.config/khan-agent-profiles/telegram.mcp.json" ]] && echo "ok   Telegram and the README stay out"
echo fake-key-two >"$T/b/$coolify"; echo fake-key-fresh >"$T/b/$relay"
sync b; sync a
expect a $coolify fake-key-two "a changed key travels"; expect a $relay fake-key-fresh "a new key travels"
before="$(git -C "$T/repo.git" rev-parse main)"; sync a; sync b
[[ "$(git -C "$T/repo.git" rev-parse main)" == "$before" ]] && echo "ok   nothing changed, nothing committed"
echo fake-key-A3 >"$T/a/$coolify"; echo fake-key-B3 >"$T/b/$coolify"; sync a; sync b; sync a
expect a $coolify fake-key-B3 "both changed: the later sync wins"; expect b $coolify fake-key-B3 "and both laptops agree"
rm "$T/a/$coolify"; sync a; expect a $coolify fake-key-B3 "a deleted key file comes back"
if git -C "$T/repo.git" grep -q fake-key main; then echo "FAIL a plain key is in the repository"; exit 1; fi; echo "ok   the repository holds no plain key"
mkdir -p "$T/c/.config/chezmoi"; chezmoi age-keygen --output="$T/c/.config/chezmoi/key.txt" 2>/dev/null
if sync c join 2>/dev/null; then echo "FAIL a laptop nobody allowed read the keys"; exit 1; fi; echo "ok   a laptop nobody allowed cannot read them"
rm -rf "$T/c/.local" "$T/c/.config/chezmoi/chezmoi.toml"
sync a allow "$(pub "$T/c/.config/chezmoi/key.txt")"; sync c join
expect c $coolify fake-key-B3 "an allowed laptop can"; sync b; expect b $coolify fake-key-B3 "and the others still can"
echo leak >"$T/a/.local/share/chezmoi/dot_leak"; if sync a 2>/dev/null; then echo "FAIL an unencrypted file was pushed"; exit 1; fi
[[ "$(git -C "$T/repo.git" ls-tree -r --name-only main)" != *leak* ]] && echo "ok   an unencrypted file is never pushed"
