#!/usr/bin/env bash
set -euo pipefail

root="$(dirname "$0")"
graph=/dev/media0
bridge_name='tc358743 3-000f'
bridge=$(media-ctl -d "$graph" -e "$bridge_name")
capture_name=${2:-rkisp1_mainpath}
case "$capture_name" in
    rkisp1_mainpath) format=NV12; sample=csi-sample.nv12; bytes=6220800 ;;
    rkisp1_selfpath) format=YUYV; sample=csi-sample.yuyv; bytes=8294400 ;;
    *) echo 'Unrecognized King3288 capture path' >&2; exit 2 ;;
esac
capture=$(media-ctl -d "$graph" -e "$capture_name")

python3 "$root/configure-tc358743.py" prepare "$bridge" "$root/king3288-1080p30.edid"
if [[ ${1:-} == --prepare-only ]]; then
    exit 0
fi
for _ in $(seq 1 12); do
    if timings=$(v4l2-ctl -d "$bridge" --query-dv-timings 2>/dev/null); then
        break
    fi
    sleep 1
done
printf '%s\n' "$timings"
grep -Eq 'Active width:[[:space:]]+1920$' <<<"$timings"
grep -Eq 'Active height:[[:space:]]+1080$' <<<"$timings"
grep -Eq 'Pixelclock:[[:space:]]+74250000 Hz' <<<"$timings"
v4l2-ctl -d "$bridge" --set-dv-bt-timings=query
v4l2-ctl -d "$bridge" --list-ctrls
media-ctl -d "$graph" -V "\"$bridge_name\":0 [fmt:UYVY8_1X16/1920x1080 field:none]"
media-ctl -d "$graph" -V '"rkisp1-isp-subdev":0 [fmt:UYVY8_1X16/1920x1080 field:none crop:(0,0)/1920x1080]'
media-ctl -d "$graph" -V '"rkisp1-isp-subdev":2 [fmt:YUYV8_2X8/1920x1080 field:none crop:(0,0)/1920x1080]'
v4l2-ctl -d "$capture" --set-fmt-video="width=1920,height=1080,pixelformat=$format" --get-fmt-video
v4l2-ctl -d "$capture" --set-selection=target=crop,left=0,top=0,width=1920,height=1080
python3 "$root/configure-tc358743.py" color "$bridge"
if [[ ${1:-} == --configure-only ]]; then
    exit 0
fi
timeout -k 3 12 v4l2-ctl -d "$capture" --stream-mmap=4 --stream-skip=12 --stream-count=2 \
    --stream-to="$root/$sample"
test "$(stat -c %s "$root/$sample")" = "$bytes"
stat -c 'Captured %s bytes' "$root/$sample"
