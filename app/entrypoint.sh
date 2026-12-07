#!/bin/sh
set -eu

# 提供自定义参数时，直接用这些参数启动 lookbusy。
if [ "$#" -gt 0 ]; then
    exec /app/lookbusy/lookbusy "$@"
fi

exec python3 /app/lookbusy/load.py
