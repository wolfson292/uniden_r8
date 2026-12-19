#!/usr/bin/env python3
"""Extract the USB NV-settings bit layout from the decompiled R Series Tool
UserSetting<model>.cs (one version class). Prints a Markdown table.
usage: nv_layout.py UserSettingR8.cs v144"""
import re, sys
src = open(sys.argv[1], encoding="utf-8").read()
cls = sys.argv[2]
start = src.index(f"private class {cls} ")
nxt = src.find("\n\tprivate class ", start + 10)
body = src[start: nxt if nxt > 0 else len(src)]
enum = re.search(r"enum MENU\s*\{(.*?)\}", body, re.S).group(1)
names = [n.strip() for n in enum.split(",") if n.strip()]
fn = body[body.index("GetUserSettingFromNVData"): body.index("GetNVDataFromUserSetting")]
masks = {"b00000001": 1, "b00000011": 3, "b00000111": 7, "b00001111": 15, "b00011111": 31,
         "b00111111": 63, "b01111111": 127, "b11111111": 255}
rows, seen = [], set()
pat = re.compile(r"(array\[(\d+)\]|int (num\d*)|(num\d*)) = \(?array2\[(\d+)\]\[(\d)\](?: >> (\d+)\))? & BinaryDefine\.(b[01]+);")
for m in pat.finditer(fn):
    idx = m.group(2); var = m.group(3) or m.group(4)
    w, b, sh, mk = int(m.group(5)), int(m.group(6)), int(m.group(7) or 0), masks.get(m.group(8))
    width = bin(mk).count("1") if mk else "?"
    bitpos = b * 8 + sh  # little-endian word: byte 0 = bits 0..7
    name = names[int(idx)] if idx else f"({var}: scaled/combined, see code)"
    key = (w, bitpos, name)
    if key in seen: continue
    seen.add(key)
    rows.append((w, bitpos, width, name))
# whole-byte reads: array[N] = array2[W][B];
for m in re.finditer(r"array\[(\d+)\] = array2\[(\d+)\]\[(\d)\];", fn):
    rows.append((int(m.group(2)), int(m.group(3)) * 8, 8, names[int(m.group(1))]))
rows.sort()
print(f"| word | byte offset | bits | setting ({cls}) |\n|---|---|---|---|")
for w, bp, width, name in rows:
    hi = bp + (width if isinstance(width, int) else 1) - 1
    print(f"| {w} | {w*4 + bp//8} | {bp}" + (f"–{hi}" if hi != bp else "") + f" | `{name}` |")
covered = {r[3] for r in rows}
missing = [n for n in names if n not in covered]
print(f"\n{len(names)} menu items; {len(names)-len(missing)} mapped directly. Not directly mapped (derived/scaled/multi-field): " + ", ".join(f"`{n}`" for n in missing))
