# King3288 · RC4 power1 安装与恢复

**候选版，仅供有 UART2 和恢复手段的同型号板测试。** 目标是荣品 King3288、RK3288、2 GiB RAM、7,818,182,656 字节 eMMC 用户区。镜像含引导区和分区表。板型、DRAM 或容量不同均未验证。请先阅读[验收与已知问题](TESTS.md)和[第三方声明](NOTICES.md)。

## 取得与核对

从同一个 GitHub 预发行版本取得 [SHA256SUMS](SHA256SUMS) 和该清单中的全部文件。用可信渠道取得的版本提交核对清单。SHA-256 用于检测文件变化，不能替代可信发布者身份。无需管理员权限即可在 Python 3.11 以上运行以下命令。

~~~sh
python3 docs/rc4/verify.py /path/to/downloads
~~~

脚本只读取文件。它核对压缩文件、Debian 源码及版权、应用归档输入和声明原文，再解压到内存流校验整盘长度与哈希。写盘用的裸镜像需另行解压，预留至少 8 GB 空间。

~~~sh
cd /path/to/downloads
xz -dk king3288-rc4-power1.img.xz
sha256sum -c king3288-rc4-power1.img.sha256
~~~

## 首次写入

1. 先备份原始系统并准备可用的恢复入口。断电拔出 TF，接好 UART2、OTG、网线和稳定电源。请按板卡说明匹配串口电平，使用 115200 8N1、无流控。
2. 对已有兼容 U-Boot 的板，在倒计时按空格，依次执行 `mmc list`、`mmc dev 0`、`mmc info`。只有确认 0 是板载 eMMC，才执行 `ums 0 mmc 0`。没有此命令或没有可用引导器时停止。本次未验证空白芯片从 MaskROM 安装。
3. 在主机再次核实新出现的 UMS 设备、总字节数和身份。拒绝系统的初始化或格式化提示。卸载其分区，用支持整盘写入和回读的工具把解压后的 img 写到用户区 LBA 0。**会覆盖目标整盘。** 不要按示例盘号选盘，不要写入分区、boot0 或 boot1。
4. 刷新缓存并完整回读。回读的 7,818,182,656 字节必须匹配 .img.sha256。确认主机已释放设备后，在 U-Boot 用 Ctrl+C 退出 UMS，再执行 `reset`。首次启动后系统会写入新身份，此后不应再用出厂哈希比较运行盘。
5. 恢复时从已验证的恢复入口重新写入私有备份。使用公开镜像恢复会丢失个性化配置和密钥。引导区损坏时可能需要另行恢复 U-Boot。请勿发布使用过的整盘副本。

## 首次管理

先接好独立显示器和键盘，或用 UART2。按回车选择一个控制台并创建 Linux 管理员。两个控制台共享锁，没有通用账号。SSH 默认关闭。Web 仅监听板上 127.0.0.1:8081。保管好物理控制台，先完成初始化再部署到其他网络。

如需从自己的电脑访问，先在本地管理员终端执行以下操作。将占位行换成自己的 **SSH 公钥**，不要粘贴私钥。使用独立的 Web 密码。

~~~sh
install -d -m 700 ~/.ssh
umask 077
printf '%s\n' '替换为完整的单行公钥' >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
sudo ssh-keygen -A
sudo install -d -m 0755 /run/sshd
sudo /usr/sbin/sshd -t
sudo ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
ip -br address
sudo systemctl enable --now ssh
~~~

在管理电脑运行 `ssh -NT -L 127.0.0.1:18080:127.0.0.1:8081 USER@BOARD_IP`，核对现场指纹，保持窗口打开。在浏览器访问 http://127.0.0.1:18080/ 设置单独的 One-KVM 管理员。SSH 转发只承载管理连接，WebRTC 的 UDP 还要有可达路径。不要直接转发公网管理端口。

- TC358743 接好后等 EDID 就绪再开被控机。选择 rkisp1_selfpath（本次为 /dev/video1）、1920×1080、30 fps、H.264 WebRTC。板载 HDMI 输出接回自己的 CSI 输入属于诊断用途，可能需要重新探测显示器。实际部署由被控机输出 HDMI。
- 首次使用虚拟键鼠前确认 OTG 连接的是预期主机。ATX 必须先核实光耦极性、引脚和目标机电源状态。参见[硬件说明](../hardware.md)。
- power1 在关机和重启进入 shutdown.target 前将 CPU 上限设为 600 MHz，正常运行沿用内核调频策略。硬件可能保持供电或再次启动。通过串口确认文件系统已卸载并完成最终同步后再断电。若已重新进入系统，须重新走正常关机流程。

## 构建与版本差异

把 platform、integration 解压到同一空目录，按 rc4/README.md 在隔离环境中构建。应用包另见 BUILD-RC4.md，包含已应用修改的完整代码。[首次视频补丁](setup.patch)供审阅，请勿重复应用。主仓库早期构建教程仅用于源码版。构建依赖版本和时间戳可能变化，未承诺逐位复现。

RC4 相比 RC3 更新 19 个 Debian 二进制包，修正 RTT 显示、丢包统计及有线地址生成，提供登录前可访问的对应源码。video1 追加首次配置的视频锁和即时应用，设备离线时保留已创建账号。源码包和设备上的下载副本应一致。

[包版本](packages.tsv) · [Debian 源文件](sources.tsv) · [依赖声明](inventory.tsv) · [归档哈希与来源](inputs.tsv) · [安全公告初筛](advisories.tsv)
