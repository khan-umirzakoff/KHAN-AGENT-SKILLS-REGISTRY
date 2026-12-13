#!/usr/bin/env bash
# Microsoft APM at the pinned version, through uvx: nobody installs it globally. Linked as `apm` by setup-machine.py.
# Pre-1.0: move the pin only after bin/test_apm.sh passes on the new version.
exec uvx --from apm-cli==0.40.1 apm "$@"
