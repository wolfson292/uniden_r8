"""List Thumb BL/BLX call sites to given targets in the DA145xx BLES image, plus pointer refs."""
import sys, struct
img = open(sys.argv[1], 'rb').read(); BASE = 0x07FC0000
targets = [int(t, 16) for t in sys.argv[2:]]
def bl_target(off):
    h1, h2 = struct.unpack_from('<HH', img, off)
    if h1 & 0xF800 != 0xF000 or h2 & 0xD000 != 0xD000: return None
    s = (h1 >> 10) & 1; i10 = h1 & 0x3FF; j1 = (h2 >> 13) & 1; j2 = (h2 >> 11) & 1; i11 = h2 & 0x7FF
    imm = (s << 24) | ((1 - (j1 ^ s)) << 23) | ((1 - (j2 ^ s)) << 22) | (i10 << 12) | (i11 << 1)
    if s: imm -= 1 << 25
    return off + 4 + imm
for t in targets:
    calls = [hex(o) for o in range(0, len(img) - 4, 2) if bl_target(o) == t]
    ptrs = [hex(o) for o in range(0, len(img) - 3, 4) if struct.unpack_from('<I', img, o)[0] in (BASE + t, BASE + t + 1)]
    print(f"0x{t:05x}: bl from {calls}  ptr refs {ptrs}")
