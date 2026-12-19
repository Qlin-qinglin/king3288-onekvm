#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Offline verification. Use a trusted checkout and Python >=3.11 with assertions enabled."""
import csv
import hashlib
import lzma
import sys
import tarfile
from pathlib import Path

if not __debug__:
    raise SystemExit("Do not use Python -O")
if len(sys.argv) != 2:
    raise SystemExit("Usage: python3 verify.py DOWNLOAD_DIR")
root = Path(sys.argv[1])
here = Path(__file__).resolve().parent
manifest = (here / "SHA256SUMS").read_bytes()
assert manifest == (root / "SHA256SUMS").read_bytes(), "manifest mismatch"
for line in manifest.decode("ascii").splitlines():
    digest, name = line.split("  ")
    assert Path(name).name == name
    with (root / name).open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == digest, name
    print("PASS", name, flush=True)

def rows(name):
    with (here / name).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter="\t"))

def audit(name, expected):
    seen = set()
    with tarfile.open(root / name, "r|*") as t:
        for entry in t:
            path = entry.name.removeprefix("./")
            if path not in expected:
                continue
            assert path not in seen and entry.isfile(), path
            assert hashlib.file_digest(t.extractfile(entry), "sha256").hexdigest() == expected[path], path
            seen.add(path)
    assert expected.keys() == seen, sorted(expected.keys() - seen)[:5]
    print("PASS", name, len(seen), "members", flush=True)

src, pk = rows("sources.tsv"), rows("packages.tsv")
want = {(r["source"], r["source_version"]) for r in pk} | {("firmware-nonfree", "20250410-2")}
assert want == {(r["source"], r["version"]) for r in src}
assert want == {(r["source"], r["version"]) for r in src if r["pool_path"].endswith(".dsc")}
expected = {"debian4/" + r["pool_path"]: r["sha256"] for r in src}
expected.update({"debian4/copyright/" + r["package"]: r["copyright_sha256"] for r in pk})
audit("king3288-rc4-debian-source.tar", expected)
expected = {}
for r in rows("inputs.tsv"):
    name = r["input"]
    folder = ("deps-store/crates/" if name.endswith(".crate") else
              "deps-store/npm/" if name.endswith(".tgz") else "app/native-src/")
    expected[folder + name] = r["sha256"]
assert len(expected) == 674
audit("king3288-rc4-source.tar.gz", expected)
with tarfile.open(root / "king3288-rc4-notices.tar.gz") as t:
    index = t.extractfile("notices-public/index.tsv").read().decode().splitlines()
    hashes = {r["sha256"] for r in csv.DictReader(index, delimiter="\t")}
audit("king3288-rc4-notices.tar.gz", {"notices-public/texts/" + h: h for h in hashes})
digest, raw = (root / "king3288-rc4-video1.img.sha256").read_text().split()
length = 0
h = hashlib.sha256()
with lzma.open(root / (raw + ".xz")) as f:
    while b := f.read(4 << 20):
        length += len(b)
        h.update(b)
assert length == 7818182656 and h.hexdigest() == digest
print("PASS", raw, length, digest)
