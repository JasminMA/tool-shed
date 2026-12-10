#!/usr/bin/env bash
# Start the Toolshed helper (diagram rendering) and open the toolbox in the browser.
cd "$(dirname "$0")" || exit 1
PORT="${1:-8765}"
if curl -fs "http://127.0.0.1:$PORT/health" >/dev/null 2>&1; then
  echo "Helper already running on port $PORT"
else
  ./serve.py --port "$PORT" &
  sleep 1
fi
(xdg-open "http://127.0.0.1:$PORT/" || open "http://127.0.0.1:$PORT/") >/dev/null 2>&1
wait
