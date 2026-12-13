#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
PID_FILE="$DIR/.server.pid"
LOG_FILE="$DIR/.server.log"
PORT="${ARCH_STUDIO_PORT:-8800}"

if [ -f "$PID_FILE" ]; then
  OLD_PID="$(cat "$PID_FILE" 2>/dev/null || true)"
  if [ -n "$OLD_PID" ] && kill -0 "$OLD_PID" 2>/dev/null; then
    echo "政企架构图编辑器已在运行 (PID $OLD_PID): http://127.0.0.1:$PORT"
    exit 0
  fi
  rm -f "$PID_FILE"
fi

PYTHON_BIN=""
for candidate in /opt/homebrew/bin/python3 python3 /usr/bin/python3; do
  if command -v "$candidate" >/dev/null 2>&1; then
    if "$candidate" -c "import pptx" >/dev/null 2>&1; then
      PYTHON_BIN="$(command -v "$candidate")"
      break
    fi
  fi
done

if [ -z "$PYTHON_BIN" ]; then
  echo "错误：未找到安装 python-pptx 的 python3 环境。" >&2
  exit 1
fi

cd "$DIR"
nohup env -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY ARCH_STUDIO_PORT="$PORT" \
  "$PYTHON_BIN" "$DIR/server.py" >"$LOG_FILE" 2>&1 &
NEW_PID=$!
echo "$NEW_PID" > "$PID_FILE"

for _ in $(seq 1 30); do
  if env -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY curl -fsS "http://127.0.0.1:$PORT/api/health" >/dev/null 2>&1; then
    echo "已启动政企架构图编辑器 (PID $NEW_PID): http://127.0.0.1:$PORT"
    exit 0
  fi
  sleep 0.2
done

echo "启动超时，请检查日志：$LOG_FILE" >&2
cat "$LOG_FILE" >&2 || true
exit 1
