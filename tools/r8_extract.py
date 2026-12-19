#!/usr/bin/env python3
"""Uniden R-series (R8 focus) firmware update extractor.

Parses the merged update container (`R8_v<UI>.<DSP>.<GPS>_db<YYMMDD>.bin`)
using the same rules as Uniden's own R Series Tool v2.27 (`FWFileInfo.ReadNewFWFileInfo`),
and goes further than plain section splitting:

  * every section is written as its exact payload (`NN-<tag>.bin`) plus the
    flash image the tool would actually send (`NN-<tag>.sent.bin`)
  * the version / model id trailers are decoded (UI word: bits 0-9 version,
    10-15 model id; voice trailer is obfuscated and decoded)
  * voice DBs (STSD / SUSD / legacy sound) are de-obfuscated with the tool's
    `OldModelDecoder` (2-bit-plane transpose + subtract 0xE1) and, when the
    result is a Lapis-style phrase ROM, the phrase table is parsed and every
    phrase is written to `phrases/` with a CSV index
  * GPS DB trailers are parsed (POI count, YYYYMMDD version, region tag);
    pre-R4 `LRDB/DFDB/IRDB` databases are de-obfuscated, AES-128 `AE??` ones
    are left as-is (the key lives in the detector's UI MCU)
  * the plaintext BLE module image (`BLES`, Dialog DA14585 / Cortex-M0) is
    also wrapped as an ARM ELF at 0x07FC0000 for Ghidra/objdump
  * `manifest.json` records offsets, lengths, versions, hashes, MCU IDs

Main MCU images (ui_nu / dsp_nu / gps_nu) are ciphertext decrypted by each
MCU's bootloader; nothing here (or in the tool) can decrypt them.

Stdlib only. Usage:
    python3 r8_extract.py R8_v145.113.126_db261110.bin outdir/
    python3 r8_extract.py --info R8_v145.113.126_db261110.bin
"""
import argparse, hashlib, json, os, struct, sys

MODELS = {1: "R1", 3: "R3", 4: "R3 NZ", 5: "R3 NZK", 7: "R7", 8: "R7 NZ", 9: "R7 IL",
          14: "R4", 15: "R4 NZ", 16: "R4 IL", 17: "R4 EU", 18: "R8", 19: "R8 NZ",
          20: "R8 IL", 21: "R8 EU", 24: "R4W", 28: "R8W", 64: "R3 (rev)", 65: "R3 NZK (rev)"}
# USB bootloader MCU IDs the R Series Tool expects for each R8 target
R8_MCU_IDS = {"ui_nu": {"R8": "REN", "R8 NZ": "REP", "R8 IL": "REO", "R8 EU": "REQ", "R8W": "REN"},
              "dsp_nu": "M0A", "gps_nu": "M0@", "BLES": "M0B"}
SOUND_KEY = 0xE1
OLD_GPSDB_KEYS = {"LRDB": (0xD2, "US"), "DFDB": (0xC2, "NZ"), "IRDB": (0xE2, "IL")}
AES_GPSDB = {"AEUS": "US", "AENZ": "NZ", "AEIL": "IL", "AEEU": "EU"}
TAG_NAMES = {"GPSD": "GPS camera DB", "GASD": "GPS camera DB (2nd)", "BLES": "BLE module",
             "KEYS": "keypad MCU", "LSRS": "laser interface", "STUI": "UI (STM)",
             "STDS": "DSP (STM)", "STGP": "GPS (STM)", "STSD": "voice DB (Lapis-1)",
             "SUSD": "voice DB (Lapis-2)", "N2UI": "UI (Nuvoton 2)", "N2DS": "DSP (Nuvoton 2)",
             "N3DS": "DSP (Nuvoton 3)", "N2GP": "GPS (Nuvoton 2)", "N3GP": "GPS (Nuvoton 3)"}
LOAD_BLE = 0x07FC0000


def old_decode(data, key):
    """R Series Tool OldModelDecoder: 2-bit-plane transpose of each 4-byte group, minus key."""
    n = len(data) - len(data) % 4
    out = bytearray(n)
    for i in range(0, n, 4):
        a, b, c, d = data[i], data[i + 1], data[i + 2], data[i + 3]
        for j in range(4):
            s = 2 * j
            out[i + j] = ((((a >> s) & 3) | (((b >> s) & 3) << 2) | (((c >> s) & 3) << 4)
                           | (((d >> s) & 3) << 6)) - key) & 0xFF
    return bytes(out)


def pad512(n):
    return (n // 512 + 1) * 512 if n else 0   # the tool always adds a page, even on exact multiples


def ver_word(w):
    return {"version": w & 0x3FF, "model_id": (w >> 10) & 0x3F,
            "model": MODELS.get((w >> 10) & 0x3F, f"unknown-{(w >> 10) & 0x3F}")}


class Reader:
    def __init__(self, data):
        self.d, self.p = data, 0

    def take(self, n):
        if self.p + n > len(self.d):
            raise ValueError(f"truncated at 0x{self.p:x} (+{n})")
        b = self.d[self.p:self.p + n]; self.p += n; return b


def gpsdb_section(tag, body, off, term):
    tr = body[-12:]; region = tr[8:12].decode("latin1")
    s = dict(tag=f"{tag}:{region}", kind="gpsdb", offset=off, length=len(body),
             sent_length=len(body) - len(body) % 128, term=term)
    if region in AES_GPSDB:
        s.update(encoding="AES-128 (key in UI MCU)", country=AES_GPSDB[region],
                 poi_count=int.from_bytes(tr[0:4], "little"))
    elif region in OLD_GPSDB_KEYS:
        key, cc = OLD_GPSDB_KEYS[region]
        s.update(encoding=f"obfuscated (transpose, key 0x{key:02X})", key=key, country=cc,
                 poi_count=int.from_bytes(old_decode(tr[0:4], key), "little"))
    else:
        s.update(encoding="unknown")
    s["version"] = int.from_bytes(tr[4:8], "little")
    return s


def parse(data):
    tail = data[-4:].decode("latin1")
    hdr = data[:12]
    claimed = sum(pad512(x) for x in (int.from_bytes(hdr[0:3], "little"),
                                      int.from_bytes(hdr[4:8], "little"),
                                      int.from_bytes(hdr[8:12], "little")))
    if claimed > len(data) and (tail in AES_GPSDB or tail in OLD_GPSDB_KEYS):
        # standalone camera-DB download (e.g. R4R8_R4WR8W_GPS_DB_*.bin): a bare GPSD body
        s = gpsdb_section("GPSD", data, 0, None)
        s["description"] = "GPS camera DB (standalone file)"
        return dict(merged_file=False, nmgf_format=None, standalone_gpsdb=True, sections=[s])
    r, secs = Reader(data), []
    hdr = r.take(12)
    ui_len = int.from_bytes(hdr[0:3], "little"); has_sound = hdr[3] == 1
    dsp_len = int.from_bytes(hdr[4:8], "little"); gps_len = int.from_bytes(hdr[8:12], "little")
    snd_len = 0
    if has_sound:
        snd_len = int.from_bytes(r.take(12)[8:12], "little")
    for name, ln, term in (("ui_nu", ui_len, "DRSWMAI"), ("dsp_nu", dsp_len, "DRSWDSP"),
                           ("gps_nu", gps_len, "DRSWSUB")):
        if not ln:
            continue
        off = r.p; r.take(pad512(ln)); tr = r.take(9)
        if tr[2:9].decode("latin1") != term:
            raise ValueError(f"{name}: expected {term} at 0x{r.p - 7:x}")
        s = dict(tag=name, kind="mcu", offset=off, length=ln, sent_length=pad512(ln),
                 term=term, encoding="ciphertext (decrypted by MCU bootloader)")
        s.update(ver_word(int.from_bytes(tr[0:2], "little")))
        secs.append(s)
    if snd_len:
        off = r.p; body = r.take(snd_len); term = r.take(7).decode("latin1")
        s = dict(tag="sound_nu", kind="voice", offset=off, length=snd_len, sent_length=snd_len,
                 term=term, encoding="obfuscated (transpose, key 0xE1)")
        s["version"] = int.from_bytes(old_decode(body[-12:-8], SOUND_KEY), "little") & 0x3FF
        secs.append(s)
    merged, fmt = False, None
    while r.p < len(data):
        h = r.take(12); tag = h[0:4].decode("latin1"); ln = int.from_bytes(h[8:12], "little")
        off = r.p
        if tag == "NMGF":
            merged, fmt = True, ln
            break
        if tag in ("GPSD", "GASD"):
            body = r.take(ln)
            if tag == "GASD":
                r.take(2)
            term = r.take(7).decode("latin1")
            s = gpsdb_section(tag, body, off, term)
            secs.append(s)
        elif tag[2:4] == "SD":                                   # STSD / SUSD voice DBs
            body = r.take(ln)
            if tag == "SUSD":
                r.take(2)
            term = r.take(7).decode("latin1")
            vt = old_decode(body[-12:], SOUND_KEY)
            s = dict(tag=tag, kind="voice", offset=off, length=ln, sent_length=ln - ln % 1024,
                     term=term, encoding="obfuscated (transpose, key 0xE1)",
                     version=int.from_bytes(vt[0:4], "little") & 0x3FF,
                     trailer_text=vt[4:12].decode("latin1", "replace"))
            secs.append(s)
        else:                                                    # BLES, KEYS, LSRS, ST??, N?xx
            r.take(pad512(ln)); tr = r.take(9)
            s = dict(tag=tag, kind="mcu", offset=off, length=ln, sent_length=pad512(ln),
                     term=tr[2:9].decode("latin1"),
                     encoding="plaintext" if tag == "BLES" else "ciphertext (decrypted by MCU bootloader)",
                     version=int.from_bytes(tr[0:2], "little") & 0x3FF)
            secs.append(s)
        s["description"] = TAG_NAMES.get(tag, s.get("description", ""))
    return dict(merged_file=merged, nmgf_format=fmt, sections=secs)


def lapis_phrases(img):
    """Parse the phrase table of a decoded Lapis voice ROM: 0x55AA marker, then
    8-byte entries [0x07][start24 BE][fmt][end24 BE] from 0x80."""
    mark = img.find(b"\x55\xaa", 0, 0x100)
    if mark < 0:
        return None
    out, i, prev = [], 0x80, 0
    while i + 8 <= len(img):
        if img[i] != 0x07:
            break
        sa = int.from_bytes(img[i + 1:i + 4], "big"); ea = int.from_bytes(img[i + 5:i + 8], "big")
        if not (prev <= sa < ea <= len(img)):
            break
        out.append(dict(index=len(out), start=sa, end=ea, fmt=img[i + 4])); prev = ea; i += 8
    return dict(marker=mark, table_end=i, phrases=out) if out else None


def entropy(b):
    if not b:
        return 0.0
    import math
    c = [0] * 256
    for x in b:
        c[x] += 1
    n = len(b)
    return -sum(v / n * math.log2(v / n) for v in c if v)


def arm_elf(image, base, entry):
    """Minimal 32-bit little-endian ARM ELF with one RWX PT_LOAD."""
    ehdr = struct.pack("<16sHHIIIIIHHHHHH", b"\x7fELF\x01\x01\x01" + b"\0" * 9, 2, 40, 1, entry,
                       52, 0, 0x05000200, 52, 32, 1, 0, 0, 0)
    phdr = struct.pack("<IIIIIIII", 1, 0x1000, base, base, len(image), len(image), 7, 0x1000)
    return ehdr + phdr + b"\0" * (0x1000 - 84) + image


def extract(path, outdir):
    data = open(path, "rb").read()
    info = parse(data)
    os.makedirs(outdir, exist_ok=True)
    if os.listdir(outdir):
        sys.exit(f"{outdir} is not empty")
    for n, s in enumerate(info["sections"]):
        base = f"{n:02d}-{s['tag'].replace(':', '_')}"
        body = data[s["offset"]:s["offset"] + s["length"]]
        sent = data[s["offset"]:s["offset"] + s["sent_length"]]
        s["sha256"] = hashlib.sha256(body).hexdigest()
        s["entropy"] = round(entropy(body), 3)
        open(os.path.join(outdir, base + ".bin"), "wb").write(body)
        s["file"] = base + ".bin"
        if s["sent_length"] != s["length"]:
            open(os.path.join(outdir, base + ".sent.bin"), "wb").write(sent)
            s["sent_file"] = base + ".sent.bin"
        mcu = R8_MCU_IDS.get(s["tag"])
        if isinstance(mcu, dict):
            mcu = mcu.get(s.get("model"))
        if mcu:
            s["usb_mcu_id"] = mcu
        if s["kind"] == "voice":
            dec = old_decode(body, SOUND_KEY)
            open(os.path.join(outdir, base + ".decoded.bin"), "wb").write(dec)
            s["decoded_file"] = base + ".decoded.bin"
            s["decoded_entropy"] = round(entropy(dec), 3)
            lp = lapis_phrases(dec)
            if lp:
                pdir = os.path.join(outdir, base + "-phrases"); os.makedirs(pdir)
                with open(os.path.join(pdir, "index.csv"), "w") as f:
                    f.write("index,start,end,length,fmt\n")
                    for p in lp["phrases"]:
                        fn = f"{p['index']:03d}_fmt{p['fmt']:02X}.bin"
                        open(os.path.join(pdir, fn), "wb").write(dec[p["start"]:p["end"]])
                        f.write(f"{p['index']},0x{p['start']:06X},0x{p['end']:06X},"
                                f"{p['end'] - p['start']},0x{p['fmt']:02X}\n")
                s["phrase_rom"] = dict(marker=lp["marker"], table_end=lp["table_end"],
                                       phrases=len(lp["phrases"]),
                                       audio_start=lp["phrases"][0]["start"],
                                       audio_end=lp["phrases"][-1]["end"], dir=base + "-phrases")
        elif s["kind"] == "gpsdb" and "key" in s:
            open(os.path.join(outdir, base + ".decoded.bin"), "wb").write(old_decode(body, s["key"]))
            s["decoded_file"] = base + ".decoded.bin"
        elif s["tag"] == "BLES":
            sp, reset = struct.unpack_from("<II", body, 0)
            s["ble"] = dict(load_address=f"0x{LOAD_BLE:08X}", initial_sp=f"0x{sp:08X}",
                            reset=f"0x{reset:08X}",
                            soc="DA14585" if b"DA14585" in body else ("ESP32" if body[:1] == b"\xe9" else "?"))
            if s["ble"]["soc"] == "DA14585":
                open(os.path.join(outdir, base + ".elf"), "wb").write(arm_elf(body, LOAD_BLE, reset))
                s["elf_file"] = base + ".elf"
    man = dict(schema=2, source=os.path.basename(path), size=len(data),
               sha256=hashlib.sha256(data).hexdigest(), **info)
    json.dump(man, open(os.path.join(outdir, "manifest.json"), "w"), indent=2)
    return man


def summary(man):
    print(f"{man.get('source', '')}  merged={man['merged_file']}  NMGF format={man['nmgf_format']}")
    for s in man["sections"]:
        extra = []
        for k in ("model", "usb_mcu_id", "poi_count", "country", "trailer_text"):
            if s.get(k) is not None:
                extra.append(f"{k}={s[k]}")
        if "phrase_rom" in s:
            extra.append(f"phrases={s['phrase_rom']['phrases']}")
        if s.get("ble"):
            extra.append(f"soc={s['ble']['soc']}")
        print(f"  {s['tag']:<10} @0x{s['offset']:07X} len {s['length']:>8}  v{s['version']:<9} "
              f"{s['encoding']}  {' '.join(extra)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--info", action="store_true", help="only print the section table")
    ap.add_argument("file"); ap.add_argument("outdir", nargs="?")
    a = ap.parse_args()
    if a.info or not a.outdir:
        d = open(a.file, "rb").read()
        summary(dict(source=os.path.basename(a.file), **parse(d)))
    else:
        summary(extract(a.file, a.outdir))
