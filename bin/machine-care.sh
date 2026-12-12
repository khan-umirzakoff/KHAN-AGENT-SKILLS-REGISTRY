#!/usr/bin/env bash
# Run by the 30-minute sync timer. Two jobs, both safe to repeat:
#   1. write this machine's parallelism limits (from its cores and memory) for test and build tools;
#   2. once a week, prune caches that tools rebuild on their own.
# It never touches a session, a worktree, a repository, a Docker volume or a named image: those
# can hold work or context, so they are only counted in the log.
set -uo pipefail

CONF="$HOME/.config/agent-limits.env"
read -r CORES MEM_GB < <(python3 -c 'import os; print(os.cpu_count() or 2, os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") // 2**30)')
CORES="${CARE_CORES:-$CORES}" MEM_GB="${CARE_MEM_GB:-$MEM_GB}"   # overrides for the self-check

# Half the cores, and no more than one worker per 4 GB: test workers of our projects peak near 2-3 GB.
JOBS=$(( CORES / 2 )); BY_MEM=$(( MEM_GB / 4 ))
(( BY_MEM < JOBS )) && JOBS=$BY_MEM
(( JOBS < 1 )) && JOBS=1

LIMITS="# Written by AGENT-SKILLS-REGISTRY/bin/machine-care.sh from $CORES cores and $MEM_GB GB. Do not edit.
VITEST_MAX_WORKERS=$JOBS
PYTEST_XDIST_AUTO_NUM_WORKERS=$JOBS
CARGO_BUILD_JOBS=$JOBS
MAKEFLAGS=-j$JOBS"

if [[ "${1:-}" == "--print" ]]; then echo "$LIMITS"; exit 0; fi

mkdir -p "$(dirname "$CONF")"
[[ "$(cat "$CONF" 2>/dev/null)" == "$LIMITS" ]] || echo "$LIMITS" > "$CONF"

if [[ "$(uname)" == "Darwin" ]]; then
  # zsh reads ~/.zshenv for every shell, including the ones agents start.
  grep -qs "agent-limits.env" "$HOME/.zshenv" || \
    echo '[ -f "$HOME/.config/agent-limits.env" ] && { set -a; . "$HOME/.config/agent-limits.env"; set +a; }' >> "$HOME/.zshenv"
else
  # systemd gives environment.d to every process of the user session (after the next login).
  mkdir -p "$HOME/.config/environment.d"
  ln -sf "$CONF" "$HOME/.config/environment.d/90-agent-limits.conf"
fi

# Daily: Serena to its newest release; offline, it tries again on the next run.
DAY="$HOME/.cache/agent-machine-care.day"
if [[ -z "$(find "$DAY" -mtime -1 2>/dev/null)" ]] && command -v uv >/dev/null; then
  if uv tool upgrade serena-agent --quiet 2>/dev/null; then
    mkdir -p "$(dirname "$DAY")"; touch "$DAY"
    echo "machine-care $(date '+%Y-%m-%d %H:%M'): $(serena --version 2>/dev/null | head -1)"
  fi
fi

# Weekly cache prune. Each command only drops entries nothing refers to; the tools refill them.
STAMP="$HOME/.cache/agent-machine-care.stamp"
if [[ -z "$(find "$STAMP" -mtime -7 2>/dev/null)" ]]; then
  mkdir -p "$(dirname "$STAMP")"; touch "$STAMP"
  echo "machine-care $(date '+%Y-%m-%d %H:%M'): free before $(df -h "$HOME" | awk 'END{print $4}')"
  command -v uv >/dev/null && uv cache prune --quiet 2>/dev/null
  command -v pnpm >/dev/null && pnpm store prune >/dev/null 2>&1
  command -v npm >/dev/null && npm cache verify >/dev/null 2>&1
  if command -v docker >/dev/null && docker info >/dev/null 2>&1; then
    docker image prune -f >/dev/null 2>&1      # untagged layers only
    docker builder prune -f >/dev/null 2>&1
    echo "  left alone: $(docker volume ls -q | wc -l | tr -d ' ') Docker volumes, $(docker images -q | wc -l | tr -d ' ') images"
  fi
  echo "  free after $(df -h "$HOME" | awk 'END{print $4}')"
fi
exit 0
