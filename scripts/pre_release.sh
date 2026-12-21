#!/usr/bin/env bash
# Run by grel on dev after it writes version and rolls CHANGELOG.md; the tests have to pass
# before the release is committed. $1 is the release version.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

QT_QPA_PLATFORM=offscreen python3 -m pytest -q
