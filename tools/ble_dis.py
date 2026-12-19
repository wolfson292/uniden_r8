"""Disassemble a range of the DA145xx BLES image (Thumb, base 0x07FC0000) with ADR/LDR string annotations."""
import sys, struct, capstone
img = open(sys.argv[1], 'rb').read(); BASE = 0x07FC0000
start, end = int(sys.argv[2], 16), int(sys.argv[3], 16)
md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)
def cstr(off):
    if 0 <= off < len(img):
        s = img[off:off + 40].split(b'\0')[0]
        if len(s) >= 3 and all(32 <= c < 127 for c in s): return s.decode()
for i in md.disasm(img[start:end], BASE + start):
    off = i.address - BASE; note = ''
    hw = struct.unpack_from('<H', img, off)[0]
    if hw & 0xF800 == 0xA000:   # adr
        t = ((off + 4) & ~3) + (hw & 0xFF) * 4; s = cstr(t); note = f'; "{s}"' if s else f'; 0x{t:05x}'
    elif hw & 0xF800 == 0x4800: # ldr pc-rel
        t = ((off + 4) & ~3) + (hw & 0xFF) * 4; w = struct.unpack_from('<I', img, t)[0]
        s = cstr(w - BASE) if BASE <= w < BASE + len(img) else None
        note = f'; =0x{w:08x}' + (f' "{s}"' if s else '')
    print(f'{off:05x}: {i.mnemonic:7} {i.op_str}{note}')
