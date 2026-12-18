#!/usr/bin/env python3
"""Prepare the King3288 TC358743 for the 1080p30 CSI trial."""

import argparse
import ctypes
import os
import subprocess
import time
from pathlib import Path


class I2CMessage(ctypes.Structure):
    _fields_ = [
        ("address", ctypes.c_uint16),
        ("flags", ctypes.c_uint16),
        ("length", ctypes.c_uint16),
        ("data", ctypes.POINTER(ctypes.c_uint8)),
    ]


class I2CTransfer(ctypes.Structure):
    _fields_ = [
        ("messages", ctypes.POINTER(I2CMessage)),
        ("count", ctypes.c_uint32),
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "color", "check"))
    parser.add_argument("subdevice", type=Path)
    parser.add_argument("edid", type=Path, nargs="?")
    args = parser.parse_args()
    if args.action == "prepare" and args.edid is None:
        parser.error("prepare requires an EDID file")

    adapter = Path("/sys/bus/i2c/devices/i2c-3/of_node")
    driver = Path("/sys/bus/i2c/devices/3-000f/driver")
    if adapter.resolve().name != "i2c@ff150000" or driver.resolve().name != "tc358743":
        raise SystemExit("King3288 TC358743 is unavailable in this boot")
    bridge_node = Path("/sys/bus/i2c/devices/3-000f/of_node")
    if not bridge_node.is_dir() or not args.subdevice.is_char_device():
        raise SystemExit("TC358743 device tree or V4L2 subdevice unavailable")

    libc = ctypes.CDLL(None, use_errno=True)
    libc.ioctl.argtypes = (ctypes.c_int, ctypes.c_ulong, ctypes.c_void_p)
    libc.ioctl.restype = ctypes.c_int
    fd = os.open("/dev/i2c-3", os.O_RDWR | os.O_CLOEXEC)

    def transfer(*messages):
        array = (I2CMessage * len(messages))(*messages)
        request = I2CTransfer(array, len(messages))
        result = libc.ioctl(fd, 0x0707, ctypes.byref(request))
        if result < 0:
            raise OSError(ctypes.get_errno(), "TC358743 I2C transfer failed")
        if result != len(messages):
            raise OSError(f"Incomplete I2C transfer: {result} of {len(messages)}")

    def read(register, size=1):
        address = (ctypes.c_uint8 * 2)(register >> 8, register & 0xff)
        data = (ctypes.c_uint8 * size)()
        transfer(I2CMessage(0x0f, 0, 2, address), I2CMessage(0x0f, 1, size, data))
        return int.from_bytes(bytes(data), "little")

    def write(register, value, size=1):
        payload = register.to_bytes(2, "big") + value.to_bytes(size, "little")
        data = (ctypes.c_uint8 * len(payload)).from_buffer_copy(payload)
        transfer(I2CMessage(0x0f, 0, len(payload), data))

    try:
        if args.action == "check":
            good = (read(0x0002, 2) & 1) == 0 and (read(0x85c7) & 3) == 2
            good = good and (read(0x85ca), read(0x85cb)) == (0, 1)
            good = good and (read(0x8540), read(0x8541)) == (0x8c, 0x0a)
            if read(0x8520) & 1:
                good = good and (read(0x8544) & 1) != 0
            raise SystemExit(0 if good else 3)

        if args.action == "color":
            vout_set2 = read(0x8573)
            if (vout_set2 & 0xc0) != 0xc0:
                raise SystemExit("Set TC358743 output to UYVY8_1X16 first")
            desired = (vout_set2 & ~3) | 1
            if vout_set2 != desired:
                write(0x8573, desired)
            if read(0x8573) != desired:
                raise SystemExit("TC358743 VOUT auto color conversion did not take effect")
            return

        edid = args.edid.read_bytes()
        if (len(edid) != 256 or edid[:8] != bytes.fromhex("00ffffffffffff00")
                or edid[126] != 1 or any(sum(edid[i:i + 128]) % 256 for i in (0, 128))):
            raise SystemExit("Expected a valid two-block 1080p30 EDID")

        # SYSCTL uses a two-byte write. The measurement clock defaults to
        # 42 MHz until configured for this module's 27 MHz oscillator.
        sysctl = read(0x0002, 2)
        if sysctl & 1:
            write(0x0002, sysctl & ~1, 2)
        if read(0x0002, 2) & 1:
            raise SystemExit("TC358743 remains in sleep mode")
        for register, value in ((0x8540, 0x8c), (0x8541, 0x0a)):
            if read(register) != value:
                write(register, value)
            if read(register) != value:
                raise SystemExit("TC358743 reference clock setting did not take effect")

        def read_edid():
            return bytes(read(0x8c00 + offset) for offset in range(len(edid)))

        def edid_matches():
            length = (read(0x85cb) << 8) | read(0x85ca)
            return length == len(edid) and read_edid() == edid

        if edid_matches() and (read(0x85c7) & 3) == 2:
            if (read(0x8520) & 1) and not (read(0x8544) & 1):
                write(0x8544, read(0x8544) | 1)
            print("TC358743 EDID verified and DDC enabled")
            return

        # Inform the driver how many blocks were installed. Then repair any
        # bytes that the driver's burst I2C transfer wrote incorrectly.
        subprocess.run([
            "v4l2-ctl", "-d", str(args.subdevice),
            f"--set-edid=pad=0,format=raw,file={args.edid}",
        ], check=True)
        time.sleep(0.15)
        hpd = read(0x8544)
        write(0x8544, hpd & ~1)
        for offset, (actual, expected) in enumerate(zip(read_edid(), edid)):
            if actual != expected:
                write(0x8c00 + offset, expected)
        if not edid_matches():
            raise SystemExit("TC358743 EDID readback differs")
        write(0x85c7, (read(0x85c7) & ~3) | 2)
        if (read(0x85c7) & 3) != 2:
            raise SystemExit("TC358743 DDC setting did not take effect")
        time.sleep(0.2)
        write(0x8544, hpd | 1 if read(0x8520) & 1 else hpd)
        print("TC358743 EDID verified and DDC enabled")
    finally:
        os.close(fd)


if __name__ == "__main__":
    main()
