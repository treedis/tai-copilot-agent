#!/usr/bin/env bash
# Usage: scripts/package.sh <auth-config-id>   (from the Teams developer portal)
set -euo pipefail
id="${1:?auth config id is missing}"
root="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cp -R "$root/appPackage/." "$work/"
AUTH_ID="$id" python3 - "$work/plugin.json" <<'PY'
import os, sys
path = sys.argv[1]
text = open(path).read()
mark = "${{TREEDIS_AUTH_CONFIG_ID}}"
assert text.count(mark) == 1, "auth placeholder not found"
open(path, "w").write(text.replace(mark, os.environ["AUTH_ID"]))
PY
mkdir -p "$root/build"
rm -f "$root/build/tai-copilot.zip"
(cd "$work" && zip -qrXD "$root/build/tai-copilot.zip" . -x '.*')
echo "build/tai-copilot.zip"
