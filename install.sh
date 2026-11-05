#!/usr/bin/env bash
set -euo pipefail
REPO="$(cd "$(dirname "$0")" && pwd)"
exec "${BUILD_OS_PYTHON:-python3}" "$REPO/bin/build-install.py" "$@"
