# King3288 OneKVM

荣品 King3288（RK3288、ARMv7）上的 OneKVM 适配，面向通过 HDMI 和 USB OTG 管理的电脑。这个仓库提供补丁、构建脚本、安装说明和实测记录。

| 功能 | 验证范围 |
| --- | --- |
| TC358743 HDMI → 双通道 CSI‑2 → RKISP1 → VEPU1 → H.264 WebRTC | 一块 King3288 完成 1920×1080 冷启动和短时实测。独立接收端解出 340 帧，平均 30.06 FPS，RTP 丢包 0 |
| USB 采集备选、键鼠、虚拟介质、ATX | King3288 与 D1900CS 测试平台联调。其他主板的 BIOS 出图需要各自验证 |
| 同型号新板 | 尚待用公开配方从空盘刷写并完成整机验收 |

适配包含 TC358743 链路初始化、1080p30 EDID、RKISP1 到 VEPU1 的 DMA‑BUF 共用缓冲区，以及在取到新帧后检查 WebRTC 发送队列的修正。库和内核的固定版本见[构建与安装](docs/build.md)。接口和适用范围见[接线与验收](docs/hardware.md)。

## 许可

OneKVM 衍生代码沿用 [AGPL‑3.0](licenses/AGPL-3.0.txt)，内核改动沿用各源文件的 SPDX 声明和 [Linux 内核许可](licenses/GPL-2.0.txt)。本仓库单独编写的文档和集成脚本以 [MIT](licenses/MIT.txt) 提供，带其他授权声明的文件依其声明。第三方源码的来源在构建文档中列出。

A board-specific HDMI-to-CSI and OneKVM port for the Rongpin King3288. The tested target is 1920×1080 at 30 FPS over H.264 WebRTC. The first release contains source and build notes. A blank-board install remains a separate validation step.
