# 构建与安装

以下命令以 Linux 构建机、Debian 13 armhf 目标板为例。构建是在已有 King3288 Debian 与 U‑Boot 环境上进行的。出厂系统或空 eMMC 需要先准备可启动的板级基线。发布包里的启动脚本适配 `mmc 0:1` 为 FAT 启动分区、`mmc 0:2` 为 Debian 根分区的布局。其他布局需要先调整脚本。

## 应用

在本仓库根目录运行。需要 Git、Node.js 22 或以上、npm 和 Docker Buildx。Rust 和 ARMv7 交叉编译工具链由容器安装。

```sh
PORT=$PWD
git clone https://github.com/mofeng-git/One-KVM.git one-kvm
git -C one-kvm checkout --detach 2a1b66938791da4ed34503dbab928173753c44a0
git -C one-kvm apply --check "$PORT/onekvm/king3288.patch"
git -C one-kvm apply "$PORT/onekvm/king3288.patch"
(cd one-kvm/web && npm ci && npm run build)
cp "$PORT/onekvm/Dockerfile.armv7" one-kvm/build/cross/Dockerfile.king3288
cp "$PORT/onekvm/Dockerfile.armv7.dockerignore" one-kvm/build/cross/Dockerfile.king3288.dockerignore
docker buildx build --target app_artifact --output type=local,dest="$PORT/dist/app" \
  -f one-kvm/build/cross/Dockerfile.king3288 one-kvm
```

`dist/app/one-kvm` 是 ARMv7 可执行文件，带内嵌前端。构建文件列出了 FFmpeg、MPP、RGA 及其他依赖的上游来源。发布版的容器配方从公共仓库和包源获取依赖，已在原板运行的二进制使用当时的构建缓存。

## 内核和启动文件

构建机需要 `gcc-arm-linux-gnueabihf`、`build-essential`、`bc`、`bison`、`flex`、`libssl-dev`、`libelf-dev`、`device-tree-compiler` 和 `u-boot-tools`。

```sh
PORT=$PWD
git clone --filter=blob:none --no-checkout https://github.com/rockchip-linux/kernel.git linux-rk
git -C linux-rk checkout --detach 470f9dccbdc42e7b8a824d0a5c5640a10e9457d2
git -C linux-rk apply --check "$PORT/kernel/king3288.patch"
git -C linux-rk apply "$PORT/kernel/king3288.patch"
bash kernel/build-fit.sh linux-rk dist/boot
```

公开配置默认从目标系统的固件目录加载无线固件。需要把 AP6212 固件编进内核时，可给构建命令设置 `FIRMWARE_DIR`，指向自行取得的固件目录。脚本会核对 Broadcom SDIO 固件、板型 NVRAM 和监管数据库四个文件。优先用 Debian 的 `firmware-brcm80211`、`wireless-regdb` 与适用于实际无线模组的板型 NVRAM。可先用有线网完成系统验收。

在板上先留存原 `boot.scr`、原 FIT 和可用的串口恢复路径。核对介质布局、镜像校验值和板型。先试启动 `rkmpp-csi-video.fit`，确认能进入 Debian，再把 `boot-csi-final.scr` 作为默认 `boot.scr`。旧 FIT 与原脚本保留在 FAT 分区。

使用兼容 U‑Boot 时，也可用一次性脚本先试。将 `rkmpp-csi-video.fit`、`csi-i2c3.once` 与 `boot-csi-video-once.scr` 放在启动分区，从串口用 `load mmc 0:1 0x10000000 /boot-csi-video-once.scr` 与 `source 0x10000000` 运行。一次性脚本依赖 U‑Boot 的 FAT 写入能力，试启动时会先清除标记。遇到新 FIT 无法启动时，可在 U‑Boot 里执行 `setenv king3288_no_csi 1`，再运行默认脚本以进入保留的旧内核。旧内核文件名需要与脚本里的路径相符。

## 运行

1. 将应用安装到 `/usr/local/lib/one-kvm/one-kvm-king3288`。在现有 OneKVM systemd 单元上参考 `runtime/40-king3288-csi.conf.example` 设置二进制与 `ONE_KVM_RKISP_DMABUF=1`。示例绑定回环地址，端口请与自己的局域网入口或反向代理对应。
2. 将 `runtime` 下的 Python 和 Shell 文件装到 `/usr/local/lib/king3288-csi`。在那里运行 `python3 make-edid-1080p30.py` 生成 EDID，并让 `recover-csi-1080p30.sh` 可执行。系统需要 `v4l-utils`。
3. 将 `runtime/king3288-csi-recovery.service` 和 `runtime/king3288-csi-recovery.timer` 安装到 `/etc/systemd/system`，执行 `systemctl daemon-reload`，再启用 timer。此服务面向该板的 `3-000f` I²C 节点和 `/dev/media0`。它读取本机 OneKVM 的设备选择，必要时重新初始化桥接器和采集格式。
4. 在 OneKVM 初始化自己的管理员。视频采集选择 `rkisp1_selfpath`，流模式选 H.264 WebRTC，编码器选 RKMPP。机器启动后用[接线与验收](hardware.md)逐项确认。冷启动时通常先给桥接链路时间安装 EDID，再启动被控机。

源码首版没有附带个人系统镜像。账号、公钥、局域网参数和公网服务通过本机配置。
