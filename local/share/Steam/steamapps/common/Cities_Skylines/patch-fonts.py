#!/usr/bin/env python3
import sys
from pathlib import Path

if len(sys.argv) != 3:
    sys.exit("Usage: python3 patch-fonts.py ORIGINAL OUTPUT")

source, target = map(Path, sys.argv[1:])
old, new = b"/usr/share/fonts", b"/tmp/somth/fonts"
data = source.read_bytes()
if not data.startswith(b"\x7fELF"):
    sys.exit("Not an ELF file")
if len(old) != len(new) or data.count(old) != 1:
    sys.exit("Expected one equal-length font path replacement")

offset = data.index(old)
with target.open("xb") as output:
    output.write(data.replace(old, new, 1))
target.chmod(source.stat().st_mode & 0o777)
print(f"Patched offset {offset}: {target}")
