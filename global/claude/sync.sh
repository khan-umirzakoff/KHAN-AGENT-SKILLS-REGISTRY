#!/usr/bin/env bash
# LaunchAgent bridge invoked by ~/Library/LaunchAgents/com.khan.global-claude-sync.plist.
# Keeps local agent rules in sync cleanly without leaking secrets or failing when offline.
set -euo pipefail

REAL_SCRIPT="$(python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "${BASH_SOURCE[0]}")"
SCRIPT_DIR="$(cd "$(dirname "$REAL_SCRIPT")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"

exec "$ROOT_DIR/bin/sync.sh"
