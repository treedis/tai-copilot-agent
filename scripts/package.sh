#!/usr/bin/env bash
# Usage: scripts/package.sh <auth-config-id> [cw-ref]
#   auth-config-id  from the Teams developer portal
#   cw-ref          the treedis/cw branch that runs on prod (default: main)
# Needs the GitHub CLI (`gh`) with read access to the private treedis/cw repo.
set -euo pipefail
id="${1:?auth config id is missing}"
ref="${2:-main}"
root="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cp -R "$root/appPackage/." "$work/"
gh api -H 'Accept: application/vnd.github.raw' \
  "repos/treedis/cw/contents/backend/apps/mcp/tools.snapshot.json?ref=$ref" |
  AUTH_ID="$id" python3 -I "$root/scripts/fill-plugin.py" "$work"
mkdir -p "$root/build"
rm -f "$root/build/tai-copilot.zip"
(cd "$work" && zip -qrXD "$root/build/tai-copilot.zip" . -x '.*')
echo "build/tai-copilot.zip"
