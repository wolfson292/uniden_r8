"""Find code referencing strings in the DA145xx BLES image (base 0x07FC0000) and disassemble the referencing function."""
import sys, struct, re, capstone
img = open(sys.argv[1], 'rb').read(); BASE = 0x07FC0000
targets = sys.argv[2:]
md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB); md.detail = False
def str_addr(s):
    i = img.find(s.encode() + b'\0'); return None if i < 0 else BASE + i
def pool_refs(addr):
    p = struct.pack('<I', addr); out = []; i = img.find(p)
    while i != -1:
        if i % 4 == 0: out.append(i)
        i = img.find(p, i + 1)
    return out
def ldr_users(pool_off):
    """Thumb 'ldr rX,[pc,#imm]' (0x48xx-0x4fxx) within 1020 bytes before the pool word."""
    users = []
    for pc in range(max(0, pool_off - 1024), pool_off, 2):
        hw = struct.unpack_from('<H', img, pc)[0]
        if hw & 0xF800 == 0x4800 and ((pc + 4) & ~3) + (hw & 0xFF) * 4 == pool_off: users.append(pc)
    return users
def adr_users(off):
    """Thumb 'adr rX, label' (0xA0xx-0xA7xx) that point at off."""
    return [pc for pc in range(max(0, off - 1024), off, 2)
            if (struct.unpack_from('<H', img, pc)[0] & 0xF800) == 0xA000
            and ((pc + 4) & ~3) + (struct.unpack_from('<H', img, pc)[0] & 0xFF) * 4 == off]
def func_start(off):
    for pc in range(off, max(0, off - 4096), -2):
        hw = struct.unpack_from('<H', img, pc)[0]
        if hw & 0xFF00 == 0xB500: return pc   # push {..., lr}
    return off - 64
for t in targets:
    a = str_addr(t) if not t.startswith('0x') else int(t, 16)
    print(f"### {t} @ {a and hex(a)}")
    if a is None: continue
    for u in adr_users(a - BASE):
        print(f"  adr at 0x{u:05x} (func ~0x{func_start(u):05x})")
    for po in pool_refs(a):
        for u in ldr_users(po):
            print(f"  pool 0x{po:05x} <- ldr at 0x{u:05x} (func ~0x{func_start(u):05x})")
