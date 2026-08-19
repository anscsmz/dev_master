#!/usr/bin/env bash
# 单次前台安装脚本：全量日志落盘，stdout 仅用于状态标记
# 用法: install_fg.sh <dir> <cache>
set -u
DIR="$1"
CACHE="$2"
NODE="C:/Users/wen34/.workbuddy/binaries/node/versions/22.22.2/node.exe"
NPM="C:/Users/wen34/.workbuddy/binaries/node/versions/22.22.2/node_modules/npm/bin/npm-cli.js"
LOG="D:/work01/02/dev_master/install_fg2.log"
{
  echo "########## [$DIR] start $(date) ##########"
  cd "D:/work01/02/dev_master/$DIR" || { echo "[$DIR] CD_FAIL"; exit 1; }
  "$NODE" "$NPM" install --no-save --no-package-lock --legacy-peer-deps \
    --registry=https://mirrors.cloud.tencent.com/npm/ \
    --cache="$CACHE" --no-audit --no-fund --loglevel=http \
    --fetch-retries=10 --fetch-retry-mintimeout=500 --fetch-retry-maxtimeout=5000 \
    --fetch-timeout=30000 --prefer-offline
  echo "[$DIR] EXIT=$? $(date)"
  echo "########## [$DIR] end ##########"
} >> "$LOG" 2>&1
tail -n 5 "$LOG"
