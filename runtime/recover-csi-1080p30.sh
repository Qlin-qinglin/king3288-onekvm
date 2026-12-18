#!/usr/bin/env bash
set -euo pipefail

root=$(dirname "$(readlink -f "$0")")
bridge=$(media-ctl -d /dev/media0 -e 'tc358743 3-000f')
capture=$(media-ctl -d /dev/media0 -e rkisp1_mainpath)
selfpath=$(media-ctl -d /dev/media0 -e rkisp1_selfpath)

# Leave other OneKVM capture sources alone, including the USB fallback.
if ! capture_name=$(python3 - "$capture" "$selfpath" <<'PY'
import json
from pathlib import Path
import sqlite3
import sys

with sqlite3.connect("file:/etc/one-kvm/one-kvm.db?mode=ro", uri=True) as db:
    row = db.execute("SELECT value FROM config WHERE key='app_config'").fetchone()
video = json.loads(row[0])["video"]
device = video.get("device")
if device:
    selected = Path(device).resolve()
    for name, path in zip(("rkisp1_mainpath", "rkisp1_selfpath"), sys.argv[1:]):
        if selected == Path(path).resolve():
            print(name)
            break
    else:
        raise SystemExit(1)
else:
    raise SystemExit(1)
PY
)
then
    exit 0
fi

pending=/run/king3288-csi/reconfigure
if python3 "$root/configure-tc358743.py" check "$bridge"; then
    [[ -e $pending ]] || exit 0
else
    result=$?
    [[ $result == 3 ]] || exit "$result"
    touch "$pending"
    python3 "$root/configure-tc358743.py" prepare "$bridge" "$root/king3288-1080p30.edid"
fi

# Leave ATX/HID up while the PC is off or still negotiating HDMI.
timing=$(v4l2-ctl -d "$bridge" --query-dv-timings) || exit 0
grep -Eq 'Active width:[[:space:]]+1920$' <<<"$timing" || exit 0
grep -Eq 'Active height:[[:space:]]+1080$' <<<"$timing" || exit 0
grep -Eq 'Pixelclock:[[:space:]]+74250000 Hz' <<<"$timing" || exit 0

if systemctl is-active --quiet one-kvm; then
    trap 'systemctl start one-kvm' EXIT
    systemctl stop one-kvm
fi
bash "$root/capture-csi-1080p30.sh" --configure-only "$capture_name"
unlink "$pending"
echo 'Recovered TC358743 1920x1080p30 capture'
