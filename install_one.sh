#!/usr/bin/env bash
# 单个前端依赖安装脚本（避免 Windows Defender 锁 package.json 写导致 EPERM）
# 用法: install_one.sh <dir> <cache> <log>
set -u
DIR="$1"
CACHE="$2"
LOG="$3"
NODE_NPM="C:/Users/wen34/.workbuddy/binaries/node/versions/22.22.2/node_modules/npm/bin/npm-cli.js"
MIRROR="http://registry.npmmirror.com"
cd "$DIR" || { echo "[$DIR] cd failed" >> "$LOG"; exit 1; }
for i in $(seq 1 40); do
  echo "=== attempt $i $(date) ===" >> "$LOG"
  node "$NODE_NPM" install --no-save --no-package-lock --legacy-peer-deps \
    --registry=$MIRROR --cache="$CACHE" --no-audit --no-fund --loglevel=error >> "$LOG" 2>&1
  R=$?
  if [ $R -eq 0 ]; then
    echo "[$DIR] OK at attempt $i $(date)" >> "$LOG"
    exit 0
  fi
  echo "[$DIR] attempt $i FAILED R=$R" >> "$LOG"
  sleep 4
done
echo "[$DIR] GAVE_UP" >> "$LOG"
exit 2
