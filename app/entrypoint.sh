#!/bin/sh
set -eu

# 提供自定义参数时，直接用这些参数启动 lookbusy。
if [ "$#" -gt 0 ]; then
    exec /app/lookbusy/lookbusy "$@"
fi

# 按设置的百分比计算内存字节数，并向下取整到整个内存页。
memory_bytes=$(awk -v page_size="$(getconf PAGESIZE)" \
    -v percent="${LOOKBUSY_MEMORY_PERCENT:?pass the memory_percent setting from start.sh}" '
    BEGIN {
        if (percent !~ /^([0-9]+([.][0-9]+)?|[.][0-9]+)$/ || percent + 0 > 100) {
            print "LOOKBUSY_MEMORY_PERCENT must be between 0 and 100." > "/dev/stderr"
            exit 2
        }
    }
    $1 == "MemTotal:" {
        printf "%.0f\n", int($2 * 1024 * (percent / 100) / page_size) * page_size
        exit
    }
' /proc/meminfo)

exec /app/lookbusy/lookbusy -c "${LOOKBUSY_CPU_PERCENT:?pass the cpu_percent setting from start.sh}" -m "$memory_bytes"
