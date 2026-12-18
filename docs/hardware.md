# 接线与验收

## 已验证硬件

- 荣品 King3288，RK3288，2 GB RAM，8 GB eMMC。其他 PCB 批次和 eMMC 几何待验证。
- TC358743XBG 桥接板，27 MHz 参考时钟，走 MIPI CSI‑2 数据通道 1、2。配置是 297 MHz 链路时钟，即每条数据通道 594 Mbps。
- 测试机为 D1900CS。其 BIOS 会在上电时检测显示设备，联调时先让 King3288 完成 EDID 初始化，再启动测试机。
- USB 备选用过 MS2130 系列 UVC 采集卡。主要播放路径采用 H.264 WebRTC，测试分辨率为 1920×1080。

HDMI 从被控机输出，接到桥接板的 **HDMI IN**。通过适配板把桥接板的 CSI 接到 King3288 的 J24。不同模组的排线触点方向、供电脚与电平可能不同。请按手上 PCB 版本核对 J24、22 针模组端及转接板原理图，在断电状态核对排线与供电。CSI 的 D‑PHY 差分对使用相应的直连布线，控制信号和供电按具体电路处理。本仓库的设备树描述已验证的 Linux 连接关系。

King3288 用自己的电源和网络，USB OTG 口连到被控机 USB 主机口。ATX 需通过光耦或隔离干接点，先核对 J105 方向和被控主板的前面板针脚。

| King3288 J105 | Linux GPIO | 测试配置 |
| --- | --- | --- |
| 15 | GPIO0_B3，bank 0 offset 11 | PWR_SW，高有效输出 |
| 17 | GPIO7_C5，bank 7 offset 21 | RESET_SW，高有效输出 |
| 10 | GPIO8_A3，bank 8 offset 3 | PWR_LED，低有效输入 |
| 12 | GPIO5_C1，bank 5 offset 17 | HDD_LED，低有效输入 |

GPIO 字符设备编号可能随内核变化。配置 OneKVM 前，按 GPIO bank 标签确认实际 `/dev/gpiochipN`。HDD 灯的短脉冲可能在网页刷新间隔内结束。

## 验收

1. 用串口或本地控制台确认系统从预期介质启动，板端网卡拿到自己的地址。
2. 执行 `media-ctl -d /dev/media0 -p`，确认 TC358743、MIPI D‑PHY、RKISP1 和 selfpath 都可见。用 `media-ctl -d /dev/media0 -e 'tc358743 3-000f'` 找桥接 subdev，再用 `v4l2-ctl -d DEVICE --query-dv-timings` 查输入。预期 1920×1080 渐进、74.25 MHz。
3. OneKVM 视频采集选择 `rkisp1_selfpath`，用 H.264 WebRTC 验证 BIOS、系统画面和连续滚屏。日志中应出现 `RKISP capture using a shared padded YUYV DMA-BUF pool`。
4. 确认键鼠、虚拟介质识别和 ATX 电源动作，再做一次冷启动。公共发布的换板验收还要验证首次开机时的身份与凭据初始化。
