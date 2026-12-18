#!/usr/bin/env bash
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
linux="$(realpath "$1")"
out="$(realpath -m "$2")"
cross="${CROSS_COMPILE:-arm-linux-gnueabihf-}"
jobs="${JOBS:-4}"
mkdir -p "$out/kernel-build"

cp "$here/csi-kernel.config" "$out/kernel-build/.config"
if [[ -n ${FIRMWARE_DIR:-} ]]; then
    firmware="$(realpath "$FIRMWARE_DIR")"
    files=(brcm/brcmfmac43430a0-sdio.bin brcm/brcmfmac43430a0-sdio.txt
           regulatory.db regulatory.db.p7s)
    for file in "${files[@]}"; do
        test -r "$firmware/$file"
    done
    "$linux/scripts/config" --file "$out/kernel-build/.config" \
        --set-str EXTRA_FIRMWARE "${files[*]}" --set-str EXTRA_FIRMWARE_DIR "$firmware"
fi
make -C "$linux" O="$out/kernel-build" ARCH=arm CROSS_COMPILE="$cross" olddefconfig
for option in VIDEO_ROCKCHIP_RKISP1 VIDEO_TC358743 PHY_ROCKCHIP_MIPI_RX; do
    grep -Fx "CONFIG_$option=y" "$out/kernel-build/.config"
done
make -C "$linux" O="$out/kernel-build" ARCH=arm CROSS_COMPILE="$cross" -j"$jobs" \
    zImage rockchip/rk3288-king3288.dtb
cp "$out/kernel-build/arch/arm/boot/zImage" "$out/csi-zImage"
bash "$here/pack-fit.sh" \
    "$out/kernel-build/arch/arm/boot/dts/rockchip/rk3288-king3288.dtb" "$out"
