#!/usr/bin/env bash
# Authored by: Shubham Tapadiya
# Created: 2026-12-28
# Updated: 2026-12-28
# Starts the step-by-step guide. On a Mac you can double-click this file.
set -euo pipefail
cd "$(dirname "$0")"

# A double-clicked script does not get the PATH that Terminal sets up.
PATH="$PATH:/opt/homebrew/bin:/usr/local/bin"
PATH="$PATH:$HOME/Library/Android/sdk/platform-tools:$HOME/Android/Sdk/platform-tools"
export PATH PYTHONPATH="$PWD/src"

for python in python3 python3.14 python3.13 python3.12 python3.11 python3.10; do
    if "$python" -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null; then
        exec "$python" -m tv_unload "$@" guide
    fi
done
echo "Python 3.10 or newer is needed. Get it from https://www.python.org/downloads/" >&2
exit 1
