#!/usr/bin/env python3
"""Uniden R-series 'OldModelDecoder' (from the R Series Tool): 2-bit-plane
transpose of each 4-byte group, then subtract a 1-byte key.
usage: old_decoder.py <in> <out> <keyhex> [offset] [length]"""
import sys, math, collections
def decode(data, key):
    out = bytearray(len(data) - len(data) % 4)
    for i in range(0, len(out), 4):
        a, b, c, d = data[i:i+4]
        for j in range(4):
            s = 2 * j
            v = ((a >> s) & 3) | (((b >> s) & 3) << 2) | (((c >> s) & 3) << 4) | (((d >> s) & 3) << 6)
            out[i + j] = (v - key) & 0xFF
    return bytes(out)
def entropy(b):
    c = collections.Counter(b); n = len(b)
    return -sum(v / n * math.log2(v / n) for v in c.values())
if __name__ == "__main__":
    src, dst, key = sys.argv[1], sys.argv[2], int(sys.argv[3], 16)
    data = open(src, "rb").read()
    off = int(sys.argv[4], 0) if len(sys.argv) > 4 else 0
    ln = int(sys.argv[5], 0) if len(sys.argv) > 5 else len(data) - off
    out = decode(data[off:off + ln], key)
    open(dst, "wb").write(out)
    print(f"in entropy {entropy(data[off:off+ln]):.3f}  out entropy {entropy(out):.3f}  len {len(out)}")
