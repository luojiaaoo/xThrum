#!/bin/sh
set -eu

# 按启动脚本设置的标签找到容器，先正常停止正在运行的实例。
label=io.lookbusy.managed=true
containers=$(docker ps --filter "label=$label" --format '{{.ID}}')
if [ -n "$containers" ]; then
    printf '%s\n' "$containers" | xargs docker stop
fi

# 移除已停止和已创建的实例，下次启动时重新读取 start.sh 的配置。
stopped=$(docker ps --all --filter "label=$label" --filter status=created --filter status=exited --format '{{.ID}}')
if [ -n "$stopped" ]; then
    printf '%s\n' "$stopped" | xargs docker rm
fi
