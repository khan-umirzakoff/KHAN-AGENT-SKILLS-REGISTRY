#!/usr/bin/env bash
# Keeps the agents' keys the same on the laptops. chezmoi stores each key file, encrypted with age, in a private
# repository; the sync timer runs this after pulling the rules. This file holds paths only, never a key.
#   sync-keys.sh          send local changes, take the other laptop's, write the key files
#   sync-keys.sh template PUBLIC_KEY...   the repository's chezmoi settings, encrypting to these laptops
#   sync-keys.sh allow PUBLIC_KEY         let one more laptop read the keys (run where they already work)
#   sync-keys.sh join     first run on a laptop that has its own ~/.config/chezmoi/key.txt
# A key file changed on either laptop travels by itself, a new one too when it matches KEYS. If both laptops changed
# the same key since the last sync, the later sync wins; the repository's history keeps the other.
set -euo pipefail
umask 077
shopt -s nullglob
REPO="${AGENT_KEYS_REPO:-https://github.com/khan-umirzakoff/agent-keys.git}"
KEY="$HOME/.config/chezmoi/key.txt"
SRC="$HOME/.local/share/chezmoi"
P="$HOME/.config/khan-agent-profiles"
export GIT_TERMINAL_PROMPT=0

if [[ "${1:-}" == template ]]; then  # .chezmoi.toml.tmpl of the repository, for these public keys
  printf 'encryption = "age"\nuseBuiltinAge = true\numask = 0o077\n[age]\n    identity = "{{ .chezmoi.homeDir }}/.config/chezmoi/key.txt"\n    recipients = ['
  printf '"%s", ' "${@:2}"; printf ']\n'
  exit 0
fi
command -v chezmoi >/dev/null || exit 0
[[ -f "$KEY" ]] || exit 0
cz() { chezmoi --no-tty "$@" </dev/null; }
# Files only: the folders keep each laptop's own permissions.
write_keys() {
  cz managed --include files --path-style absolute | while read -r file; do mkdir -p "$(dirname "$file")"; done
  cz apply --force --include files
}
save() {
  git -C "$SRC" add -A
  git -C "$SRC" diff --cached --quiet || git -C "$SRC" commit --quiet -m "$1 on $(hostname -s)"
}

if [[ "${1:-}" == join ]]; then
  [[ -d "$SRC/.git" ]] || cz init --force "$REPO"
  write_keys
  echo "keys: joined, $(cz managed --include files | wc -l | tr -d ' ') files"
  exit 0
fi
[[ -d "$SRC/.git" ]] || exit 0

if [[ "${1:-}" == allow ]]; then
  [[ "${2:-}" == age1* ]] || { echo "keys: allow needs the public key that starts with age1" >&2; exit 1; }
  git -C "$SRC" pull --quiet --rebase
  grep -qF "$2" "$SRC/.chezmoi.toml.tmpl" || sed -i.bak "s/recipients = \[/&\"$2\", /" "$SRC/.chezmoi.toml.tmpl"
  rm -f "$SRC/.chezmoi.toml.tmpl.bak"
  cz init
  cz re-add --re-encrypt
  save "Allowed one more reader"
fi
cz re-add
save "Changed"
git -C "$SRC" pull --quiet --rebase -X theirs  # in a rebase "theirs" is this laptop's change
cz init  # its settings from the repository, where a new laptop's public key may have been added

# Telegram sessions stay out: Telegram drops a session used from two machines. So do profiles with a machine's own paths.
KEYS=("$HOME"/.config/{context7,exa,serper}/api-key "$HOME"/.local/share/coolify-mcp/credentials/*
      "$P"/*.{token,secret,url} "$P"/*.{bot-token,chat-id,topics.json} "$P"/{glitchtip,cloudflare,coolify,coolify-uz}.mcp.json)
managed="$(cz managed --include files --path-style absolute)"
for file in "${KEYS[@]}"; do
  [[ -f "$file" ]] && ! grep -qxF "$file" <<<"$managed" && cz add --encrypt "$file"
done
save "Added"

plain="$(git -C "$SRC" ls-files | grep -vE '^\.|^README\.md$|(^|/)encrypted_[^/]*\.age$' || true)"
[[ -z "$plain" ]] || { echo "keys: NOT pushed, unencrypted files in the repository: $plain" >&2; exit 1; }
write_keys
git -C "$SRC" push --quiet
