#!/usr/bin/env bash
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
base="$(realpath "$1")"
out="$(realpath "$2")"
gpio=/pinctrl/gpio@ff750000
isp=/rkisp1@ff910000
iommu=/iommu@ff914000

cd "$out"
test -s csi-zImage
if fdtget "$base" "$gpio" phandle >/dev/null 2>&1; then
    echo 'Expected a King3288 baseline without a GPIO0 phandle' >&2
    exit 1
fi
if dtc -q -I dtb -O dts "$base" | grep -E 'phandle = <0x0*100>'; then
    echo 'The base tree already uses phandle 0x100' >&2
    exit 1
fi
cp "$base" prepared-base.dtb
fdtput -t x prepared-base.dtb "$gpio" phandle 100
fdtput -t s prepared-base.dtb /watchdog@ff800000 status okay
dtc -@ -Wno-gpios_property -I dts -O dtb -o csi-overlay.dtbo "$here/csi-capture-overlay.dts"
fdtoverlay -i prepared-base.dtb -o csi-capture.dtb csi-overlay.dtbo
grf=$(fdtget -t x prepared-base.dtb /syscon@ff770000 phandle)
fdtput -t x csi-capture.dtb "$isp" rockchip,grf "$grf"
if fdtget csi-capture.dtb "$isp" iommus >/dev/null 2>&1; then
    fdtput -d csi-capture.dtb "$isp" iommus
fi
fdtput -t s csi-capture.dtb "$iommu" status disabled
test "$(fdtget -t x csi-capture.dtb /regulator-camera-dvp gpio)" = '100 11 0'
test "$(fdtget csi-capture.dtb /i2c@ff150000/hdmi-bridge@f compatible)" = toshiba,tc358743

cp "$here/csi-video.its" csi-video.its
mkimage -f csi-video.its rkmpp-csi-video.fit
mkimage -A arm -T script -C none -n 'King3288 CSI Debian' \
    -d "$here/boot-csi-final.cmd" boot-csi-final.scr
sed 's@/rkmpp-csi-i2c3-probe.fit@/rkmpp-csi-video.fit@' \
    "$here/boot-csi-once.cmd" >boot-csi-video-once.cmd
mkimage -A arm -T script -C none -n 'King3288 CSI video once' \
    -d boot-csi-video-once.cmd boot-csi-video-once.scr
printf '\x31\x49\x53\x43' >csi-i2c3.once
sha256sum rkmpp-csi-video.fit boot-csi-final.scr boot-csi-video-once.scr csi-i2c3.once >SHA256SUMS
