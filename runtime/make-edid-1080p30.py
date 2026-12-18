#!/usr/bin/env python3
"""Generate a two-block HDMI EDID restricted to 1920x1080p30."""

from pathlib import Path


def finish(block):
    assert len(block) == 128
    block[127] = (-sum(block[:127])) & 0xff
    return bytes(block)


def text_descriptor(tag, text):
    return bytes((0, 0, 0, tag, 0)) + (text + "\n").ljust(13).encode("ascii")


base = bytearray(128)
base[:8] = bytes.fromhex("00 ff ff ff ff ff ff 00")
base[8:10] = ((18 << 10) | (16 << 5) | 11).to_bytes(2, "big")
base[10:12] = (1).to_bytes(2, "little")
base[16:25] = bytes((1, 36, 1, 3, 0x80, 52, 29, 120, 0x0a))
base[25:35] = bytes.fromhex("ee 91 a3 54 4c 99 26 0f 50 54")
base[38:54] = bytes((1, 1)) * 8

# 74.25 MHz, 2200x1125 totals, positive H/V sync.
timing = bytes.fromhex("01 1d 80 18 71 38 2d 40 58 2c 45 00 09 25 21 00 00 1e")
base[54:72] = timing
base[72:90] = text_descriptor(0xfc, "King3288 CSI")
base[90:108] = bytes.fromhex("00 00 00 10 00") + bytes(13)
base[108:126] = bytes.fromhex("00 00 00 10 00") + bytes(13)
base[126] = 1

cta = bytearray(128)
data = bytes.fromhex("41 a2 67 03 0c 00 10 00 00 21")
cta[:4] = bytes((2, 3, 4 + len(data), 0x10))
cta[4:4 + len(data)] = data

Path(__file__).with_name("king3288-1080p30.edid").write_bytes(finish(base) + finish(cta))
