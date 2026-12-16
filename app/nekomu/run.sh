#!/usr/bin/env sh
set -eu
SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")" && pwd)
cd "$SCRIPT_DIR"
RUN_PORT="${PORT:-${1:-4173}}"
if ! command -v node >/dev/null 2>&1; then
  echo "Node.js was not found in PATH. Please install Node.js." >&2
  exit 1
fi
URL="http://127.0.0.1:${RUN_PORT}/"
(
  sleep 1
  if command -v open >/dev/null 2>&1; then
    open "$URL"
  elif command -v xdg-open >/dev/null 2>&1; then
    xdg-open "$URL"
  fi
) >/dev/null 2>&1 &
echo "Starting nekomu..."
echo "Open: $URL"
exec node "$SCRIPT_DIR/serve.mjs" "$@"
