"""Dump the Dialog custs1 GATT attribute table from the Uniden R4/R8 BLES (BTM10, DA145xx) image.

Finds the 128-bit UUID block by searching for the R-series data-service UUID, then walks the
20-byte attm_desc_128 entries that follow: uuid*, uuid_len, perm, max_len, len, value*.
"""
import struct, sys, uuid

BASE = 0x07FC0000
KNOWN = {
    "18424398-7cbc-11e9-8f9e-2a86e4085a59": "DATA service",
    "1842467c-7cbc-11e9-8f9e-2a86e4085a59": "COMMAND service",
    "2d86686a-53dc-25b3-0c4a-f0e10c8dee20": "Data_1 settings",
    "5a87b4ef-3bfa-76a8-e642-92933c31434f": "Data_2 settings2",
    "15005991-b131-3396-014c-664c9867b917": "Data_3 POI",
    "6eb675ab-8bd1-1b9a-7444-621e52ec6823": "Data_4 alert",
    "6c290d2e-1c03-aca1-ab48-a9b908bae79e": "Data_5 telemetry",
    "2c86686a-53dc-25b3-0c4a-f0e10c8dee20": "Command write",
    "5987b4ef-3bfa-76a8-e642-92933c31434f": "Response notify",
}
SIG16 = {0x2800: "PrimaryService", 0x2803: "CharDecl", 0x2902: "CCCD", 0x2901: "UserDesc"}

def main(path):
    img = open(path, "rb").read()
    svc = img.find(uuid.UUID("18424398-7cbc-11e9-8f9e-2a86e4085a59").bytes[::-1])
    if svc < 0:
        sys.exit("data-service UUID not found; not an R-series BTM10 image?")
    def name_at(off, size):
        if struct.unpack_from("<H", img, off)[0] in SIG16 and img[off:off + 16] != img[svc:svc + 16]:
            v = struct.unpack_from("<H", img, off)[0]
            if v == 0x2800 or size == 2:
                return SIG16[v]
        if size == 16:
            u = str(uuid.UUID(bytes=img[off:off + 16][::-1]))
            return KNOWN.get(u, u)
        v = struct.unpack_from("<H", img, off)[0]
        return SIG16.get(v, f"0x{v:04x}")
    # attribute table starts at the first entry whose uuid pointer targets a 0x2800 literal
    start = None
    for o in range(svc, min(len(img) - 20, svc + 0x400), 4):
        p = struct.unpack_from("<I", img, o)[0] - BASE
        if 0 <= p < len(img) - 1 and struct.unpack_from("<H", img, p)[0] == 0x2800 and img[o + 4] == 16:
            start = o; break
    if start is None:
        sys.exit("attribute table not found")
    o = start
    while o + 20 <= len(img):
        p, size, perm, max_len, length, val = struct.unpack_from("<IBxxxIHHI", img, o)
        p -= BASE
        if not (0 <= p < len(img)) or size not in (2, 16):
            break
        n = name_at(p, size); extra = ""
        v = val - BASE
        if n == "PrimaryService" and 0 <= v < len(img):
            extra = name_at(v, length)
        elif n == "UserDesc" and 0 <= v < len(img):
            extra = repr(img[v:v + length].decode("latin-1"))
        print(f"0x{o:05x}  {n:18} perm=0x{perm:08x} max_len={max_len:4}  {extra}")
        o += 20

if __name__ == "__main__":
    main(sys.argv[1])
