#!/bin/sh
set -eu

# 设置主机 CPU 总占用的目标百分比。
cpu_percent=40
# 设置主机内存总占用的目标百分比，取值为 0 到 100。
memory_percent=60

# 用脚本所在目录定位 Docker 构建目录，支持从其他目录运行。
project_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
# 用标签标记本脚本创建的容器，供 stop.sh 查找。
label=io.lookbusy.managed=true
docker build -t lookbusy "$project_dir/app"

container=$(docker ps --all --filter "label=$label" --filter 'name=^/lookbusy$' --format '{{.ID}} {{.State}}')
case "$container" in
    '')
        # 首次创建时写入负载配置，并设置容器随 Docker 服务启动。
        docker run --detach --name lookbusy --restart=always --label "$label" \
            --env "LOOKBUSY_MEMORY_PERCENT=$memory_percent" \
            --env "LOOKBUSY_CPU_PERCENT=$cpu_percent" lookbusy "$@"
        ;;
    *' created'|*' exited')
        # 已创建的容器沿用原配置。修改配置后需要先用 stop.sh 清理。
        docker start "${container% *}"
        ;;
esac
