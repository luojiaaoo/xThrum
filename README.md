# xThrum

[English](README.en.md)

xThrum 在 Docker 中运行 `lookbusy` 和内存调节脚本，让主机的 CPU 和内存总占用接近设定值。

运行前请启动 Docker 服务，并确保当前用户可以执行 Docker 命令。

镜像构建时按目标架构选择可执行文件。默认使用 Docker 的原生架构。ARM64 使用 `app/lookbusy-arm`，x86_64（amd64）使用 `app/lookbusy-x86`。构建会检查可执行文件的架构。可用 `file app/lookbusy-arm app/lookbusy-x86` 检查两个文件。

## 来源声明

xThrum 为 Devin Carraway 开发的 `lookbusy` 提供 Docker 封装、负载配置和启停脚本。 [lookbusy 原项目](https://devin.com/lookbusy/) · [上游源码 flow2000/lookbusy](https://github.com/flow2000/lookbusy)

上游仓库附带 GNU GPL v2 许可证文本。 [上游 COPYING](https://github.com/flow2000/lookbusy/blob/master/COPYING)

## 启停

在项目根目录执行下面的命令。首次启动会构建镜像并创建名为 `lookbusy` 的容器。

```sh
./start.sh
```

查看容器状态和日志。

```sh
docker ps -a --filter 'name=^/lookbusy$'
docker logs --tail 50 lookbusy
```

停止并移除脚本管理的容器。

```sh
./stop.sh
```

容器使用 `--restart=always`。如果 Docker 服务设为开机启动，已创建的容器会随 Docker 启动。`stop.sh` 通过 `io.lookbusy.managed=true` 标签找到并移除容器，执行后可用 `./start.sh` 重新创建。

## 配置负载

在 [start.sh](start.sh) 顶部修改以下配置。百分比直接填写数字，例如 `60` 表示 60%。

| 配置项 | 默认值 | 含义 |
| --- | --- | --- |
| `cpu_percent` | `40` | 主机 CPU 总占用目标。`lookbusy` 会根据已有负载调节自身用量。 |
| `memory_percent` | `60` | 主机内存总占用目标，取值为 0 到 100。以 `MemTotal - MemAvailable` 统计已用量，按差额分配或释放。 |

应用本身的用量超过目标时，压测进程会减少自身占用。实际读数随应用负载、容器限制和监控软件的统计口径变化。

修改后重新创建容器，使配置生效。

```sh
./stop.sh && ./start.sh
```

创建容器时，可以给 `start.sh` 传入自定义命令行参数。入口脚本会将这些参数原样交给 `lookbusy`，由这些参数决定负载。

## 文件结构

```text
.
├── start.sh           构建镜像并启动容器
├── stop.sh            停止并移除容器
└── app/
    ├── Dockerfile     按目标架构打包容器镜像
    ├── entrypoint.sh  启动默认负载或转发自定义参数
    ├── load.py        启动 lookbusy 并调节内存占用
    ├── lookbusy-arm   ARM64 可执行文件
    └── lookbusy-x86   x86_64 构建所用的文件
```
