# xThrum

[简体中文](README.md)

xThrum runs `lookbusy` and a memory controller in Docker to bring the host's total CPU and memory usage toward configured targets.

Before getting started, make sure Docker is running and your user can run Docker commands.

The build selects an executable for the target architecture, which defaults to Docker's native architecture. ARM64 uses `app/lookbusy-arm`, and x86_64 (amd64) uses `app/lookbusy-x86`. The build checks that the selected executable matches the target. You can check both files with `file app/lookbusy-arm app/lookbusy-x86`.

## Credits

xThrum provides Docker packaging, load configuration, and start and stop scripts for `lookbusy`, originally developed by Devin Carraway. [Original lookbusy project](https://devin.com/lookbusy/) · [Upstream source at flow2000/lookbusy](https://github.com/flow2000/lookbusy)

The upstream repository includes the GNU GPL v2 license text. [Upstream COPYING file](https://github.com/flow2000/lookbusy/blob/master/COPYING)

## Start and stop

Run the following commands from the project root. The start script builds the image and creates a container named `lookbusy` when needed.

```sh
./start.sh
```

Check the container's status and recent logs.

```sh
docker ps -a --filter 'name=^/lookbusy$'
docker logs --tail 50 lookbusy
```

Stop and remove the managed container.

```sh
./stop.sh
```

The container uses `--restart=always`. If Docker is set to start on boot, the container starts with it. The stop script finds the container by its `io.lookbusy.managed=true` label. Run `./start.sh` to recreate it after removal.

## Configure the load

Edit these settings at the top of `start.sh`. Enter percentages as numbers, such as `60` for 60%. [start.sh](start.sh)

| Setting | Default | Description |
| --- | --- | --- |
| `cpu_percent` | `40` | Target total host CPU usage. `lookbusy` adjusts its own load based on existing usage. |
| `memory_percent` | `60` | Target total host memory usage, from 0 to 100. The controller measures used memory as `MemTotal - MemAvailable` and allocates or releases memory to close the gap. |

When applications exceed a target, the load generator reduces its own usage. Observed values depend on the application workload, container limits, and monitoring software's metrics.

Recreate the container to apply changes.

```sh
./stop.sh && ./start.sh
```

When creating a container, you can pass custom command-line arguments to `start.sh`. The entrypoint forwards them directly to `lookbusy` to configure the load.

## Project layout

```text
.
├── start.sh           Builds the image and starts the container
├── stop.sh            Stops and removes the container
└── app/
    ├── Dockerfile     Packages the image for the target architecture
    ├── entrypoint.sh  Starts the default load or forwards custom arguments
    ├── load.py        Starts lookbusy and adjusts memory usage
    ├── lookbusy-arm   Executable for ARM64 builds
    └── lookbusy-x86   File used for x86_64 builds
```
