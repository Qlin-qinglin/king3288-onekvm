# King3288 RC4 video1 · 来源与许可

这是面向荣品 King3288 的非官方适配。独立集成脚本与文档沿用 MIT，见 integration 包中的 rc4/MIT.txt。整盘含多种许可证。上游及衍生修改保留各自授权和版权。请连同所有附件保留完整声明。逐文件许可优先。

|项目|对应文件及来源|使用与复核|
|---|---|---|
|Debian 13 armhf|[包清单](packages.tsv)、[源文件及 SHA-256](sources.tsv)，debian-source 包内含版权和索引。pool_path 以 https://deb.debian.org/ 为前缀。|161 个已安装包和额外的 Wi-Fi 固件，合计 100 组源包版本。保留包内版权，分发时在同一渠道提供匹配版本源码。参见 [Debian 发行说明](https://www.debian.org/CD/vendors/legal)。|
|One-KVM 0.2.9 修改版|[上游版本](https://github.com/mofeng-git/One-KVM/tree/2a1b66938791da4ed34503dbab928173753c44a0) 加板级补丁、RC4 修订。实际源树以 king3288-rc4-source.tar.gz 为准。|保留 app/LICENSE、app/licenses 及逐文件声明。按 [AGPLv3](https://www.gnu.org/licenses/agpl-3.0.html) 第 6、13 条复核。登录页和关于页链接到同站 /king3288-rc4-source.tar.gz，代理需透传。源码副本嵌入磁盘，外发时也需独立提供。|
|Rust、Web 与原生库|[依赖声明](inventory.tsv)、源码内的 deps、锁文件、frontend-installed.json、native-src/SHA256SUMS 及原始归档，integration 包的 cargo-tree.txt 和 toolchain.tsv。|含仅供构建及其他平台使用的输入。FFmpeg 启用了 GPL 选项。x264、x265、MPP、RGA、Opus、libvpx、libyuv、libjpeg-turbo 见各自 COPYING、LICENSE、LICENSES 和文件头。另附 king3288-rc4-notices.tar.gz。编解码专利适用性需按使用地区另行判断。|
|Linux 6.12.69、RKMPP、设备树|platform 包含已修改 linux 树、rc2/kernel-src、compile.sh。integration 包含最终 linux.config、构建及安装脚本。|内核按 COPYING、LICENSES 和逐文件 SPDX 核对。不要重复应用差异补丁。|
|U-Boot 2026.10、SPL|platform 包含 uboot-src、provenance 及 boot-input，启动脚本在 integration 中。|保留上游 GPL 等声明。独立审查原始包签名与板级来源。|
|DDR 二进制|[Rockchip rkbin](https://github.com/rockchip-linux/rkbin/tree/3e288fe814e059dd06833495f845cab04ac20a5c/bin/rk32) rk3288_ddr_400MHz_v1.12.bin，SHA-256 为 6e9241e09aa6a12be37df5088e0efa1554f8ae6827939925b1aeba5b2e433d55。|按 boot-input/rkbin-LICENSE 随附声明及限制，禁止移除通知或逆向。|
|AP6212|[firmware-brcm80211 20250410-2](https://sources.debian.org/copyright/license/firmware-nonfree/20250410-2/)。integration 内的 notices/wifi 含完整版权、校验和映射。|Broadcom、Cypress 固件按对应芯片授权使用，AP6212 文本按 GPL-2.0+，板级别名使用符号链接。|

## 发行边界

应用内有 Google STUN 地址，启用相关 WebRTC 功能时须考虑外部网络通信。未预置个人 DDNS、证书或 SSH 公钥。源码中有上游示例和测试用密钥，不得作为真实凭据。无 Ventoy 引导镜像。与私人备份、测试板和开发工作区分开保存。

## 许可与对应源码的对应关系

- [归档输入](inputs.tsv)含 547 个 Cargo 包、118 个 npm 安装路径和 9 个原生库输入。配套 notices 包按 index.tsv 最后一列标注来源，按 SHA-256 查找 texts/ 原文。补充的通用条款与仓库原文分别标识。上游作者名和测试样例应随源码保留。
- [候选链接记录](candidate-map.tsv)统计链接器选取的成员，部分 C 对象已打入 Rust 归档。[动态库](needed.txt)仅列直接依赖，不能据此认定其他库未链接。FFmpeg 同时启用 GPL 和 version3。x264、x265 所核文件含 GPL 2 或以后版本。参见 [FFmpeg 许可说明](https://ffmpeg.org/doxygen/trunk/md_LICENSE.html)、[AGPL 第 13 条](https://opensource.org/license/agpl-3.0)。各部分的许可继续有效。
- serialport 的 MPL 源码见应用包 deps-store/crates。三个 Lightning CSS 包共用 7f8a861bdee476fe90c89a8badeb3fd33a99c51a，对应源码见 notices-public/build-only/lightningcss-1.32.0.tar.gz。参见 [MPL 2.0](https://www.mozilla.org/en-US/MPL/2.0/)。
- WinAPI 导入库比对使用原始 Cargo.toml.orig、build.rs、src 和 lib。Vue 6.6.4 声明来自 devtools-v6。网页解码器另附 libopus 和 puff 声明。构建工具的嵌套依赖仅按可见信息整理，不宣称完整覆盖全部间接链接。
- 本镜像不预装个人 DDNS、隧道、网页终端或公网代理配置。上游功能入口不表示已安装独立服务。不得把源码下载地址改到登录墙后。再分发修改版时同步更新源码包、下载路由和校验清单。


## 输入复核

[Cargo 锁定值与版本来源](cargo-check.tsv)包含 547 个通过锁文件校验的包，其中 542 个带有归档内的版本库标识。其余五个以 registry 版本及校验值标识，两个 WinAPI 包另有文件比对记录。[npm 校验](npm-check.tsv)使用官方注册表公布的完整性值核对 118 个实际安装路径，包含使用镜像地址的包。没有 gitHead 时以精确版本及归档摘要标识。版本标识是上游元数据，不代表所有输入都经过从 Git 重构的二进制比对。

[OSV 数据摘要](osv.sha256)对应本轮离线[初筛](advisories.tsv)。四条为弃用或维护状况。ARMv7 不走 AVX-512。应用使用内置 SQLite，只允许信任的本地用户维护数据库目录，不能用外部数据库或 WAL 覆盖。未在应用中找到直接调用 Url::origin 的路径。链接记录包含 url、crypto-bigint、curve25519-dalek 和 SQLite，不能从测试通过推导出传递依赖完全不可达。尚需跟踪原生库、内核和 Rust 公告。本版按隔离测试网络设计，不推荐直接部署在公网。
