import errno
import mmap
import os
import signal
import subprocess
import time


MEMORY_INTERVAL = 0.5
MAX_MEMORY_GROWTH = 128 * 1024 * 1024
CGROUP_RESERVE = 4 * 1024 * 1024
CGROUP_MEMORY_FILES = (
    ("/sys/fs/cgroup/memory.max", "/sys/fs/cgroup/memory.current"),
    ("/sys/fs/cgroup/memory/memory.limit_in_bytes", "/sys/fs/cgroup/memory/memory.usage_in_bytes"),
)
running = True


def stop(_signum, _frame):
    global running
    running = False


def read_fraction(name):
    try:
        percent = float(os.environ[name])
    except (KeyError, ValueError):
        raise SystemExit(f"{name} must be a number between 0 and 100.") from None
    if not 0 <= percent <= 100:
        raise SystemExit(f"{name} must be a number between 0 and 100.")
    return percent / 100


def read_proc_bytes(path, *fields):
    values = {}
    with open(path, encoding="ascii") as file:
        for line in file:
            key, _, value = line.partition(":")
            if key in fields:
                values[key] = int(value.split()[0]) * 1024
    return tuple(values[field] for field in fields)


def cgroup_headroom():
    for limit_path, usage_path in CGROUP_MEMORY_FILES:
        try:
            with open(limit_path, encoding="ascii") as file:
                limit = file.read().strip()
            if limit == "max":
                return MAX_MEMORY_GROWTH
            with open(usage_path, encoding="ascii") as file:
                # Leave room for page tables and the load generator itself.
                return max(0, int(limit) - int(file.read()) - CGROUP_RESERVE)
        except FileNotFoundError:
            continue
    return MAX_MEMORY_GROWTH


def adjust_memory(buffer, fraction):
    total, available = read_proc_bytes("/proc/meminfo", "MemTotal", "MemAvailable")
    size = len(buffer) if buffer is not None else 0
    (swapped,) = read_proc_bytes("/proc/self/status", "VmSwap")
    resident = max(0, size - swapped)
    # The host's used memory includes the resident part of our current buffer.
    used_by_others = max(0, total - available - resident)
    target = max(0, int(total * fraction) - used_by_others)
    growth = min(available, cgroup_headroom(), MAX_MEMORY_GROWTH)
    target = min(target, size + growth)
    target = target // mmap.PAGESIZE * mmap.PAGESIZE

    if target == size:
        return buffer
    if target == 0:
        buffer.close()
        return None

    try:
        if buffer is None:
            buffer = mmap.mmap(-1, target, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS)
        else:
            buffer.resize(target)
    except OSError as error:
        if error.errno != errno.ENOMEM:
            raise
        return buffer

    if target > size:
        # Touch one byte per page so the newly mapped pages use physical memory.
        buffer[size::mmap.PAGESIZE] = b"\x01" * ((target - size) // mmap.PAGESIZE)
    return buffer


def main():
    cpu_percent = os.environ.get("LOOKBUSY_CPU_PERCENT")
    if not cpu_percent:
        raise SystemExit("Pass the cpu_percent setting from start.sh.")
    memory_fraction = read_fraction("LOOKBUSY_MEMORY_PERCENT")
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)

    cpu = subprocess.Popen([
        "/app/lookbusy/lookbusy", "-c", cpu_percent, "-m", "0",
        "-n", str(os.sysconf("SC_NPROCESSORS_ONLN")),
    ])
    buffer = None
    try:
        while running:
            if cpu.poll() is not None:
                raise SystemExit(cpu.returncode or 1)
            if memory_fraction:
                buffer = adjust_memory(buffer, memory_fraction)
            time.sleep(MEMORY_INTERVAL)
    finally:
        cpu.terminate()
        if buffer is not None:
            buffer.close()
        cpu.wait()


if __name__ == "__main__":
    main()
