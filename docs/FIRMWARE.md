# Uniden R8 firmware: what can be extracted

## Getting it

Uniden posts R-series packages at `https://www.uniden.info/download/index.cfm?s=r8`. Files live under `https://www.uniden.info/download/files/<name>`. **Uniden's firmware is not redistributed in this repo.**

As of 2026-12-18:

| package | contents | notes |
|---|---|---|
| `R8_20261113.zip` (latest R8) | `R8_v145.113.126_db261110.bin`, 2,881,146 B, SHA-256 `5919cbee31e6020888142def58e900b45ee550b257a9bc49adc49f11e9d3da8e` | |
| `R8_20260407.zip` (previous one analysed here) | `R8_v141.111.125_db260407.bin`, SHA-256 `2bf37ed4c37f2f245dac7a70ca3b3beb84682890d49f55c3784f902b63a6e443` | |
| `R4R8_R4WR8W_GPS_DB_20261110.zip` | standalone camera DB, 217,100 B | |
| `R8W_20261113.zip` | `R8W_v144.113.127_db261110.bin` | for comparison only |
| `Uniden R Series Tool v2.27` (Win/Mac) | USB updater, talks to the CP210x serial port | protocol in [USB_UPDATE.md](USB_UPDATE.md) |

The R8 page lists 19 firmware drops from `R8_20221121` to `R8_20261113`. The GPS DB updates quarterly-ish.

The file name encodes the versions: `R8_v<UI>.<DSP>.<GPS>_db<YYMMDD>.bin`.

## Container layout

Parsed with **[Ashwin-Iyer1/Uniden-Firmware-Decompilation-Tool](https://github.com/Ashwin-Iyer1/Uniden-Firmware-Decompilation-Tool)** `tools/rseries.py inspect|extract`. It's stdlib-only Python and the most complete public parser. It doesn't have the R8 in its model table, so it reports model id **18** as `unknown-18`, but the generic container parse works. Its format notes credit the earlier Rust parser [RadarDetectors/uniden-firmware-tool](https://github.com/RadarDetectors/uniden-firmware-tool) (AGPL). I did not build that one, since the Python tool reads the same container.

The container is a sequence of sections. Each section is followed by a short framing record, a terminator tag `DRSW<xxx>` plus a version. The file ends with an `NMGF` footer.

| section | tag | R8 v141 | **R8 v145** | encoding | what it is |
|---|---|---|---|---|---|
| `ui_nu` | `DRSWMAI` | v141, 226,816 B | **v145**, 231,936 B | opaque (entropy 7.996) | main/UI MCU (Nuvoton per the toolkit's R7 work) |
| `dsp_nu` | `DRSWDSP` | v111, 118,784 B | **v113**, 119,296 B | opaque (7.998) | radar DSP MCU |
| `gps_nu` | `DRSWSUB` | v125 | **v126**, 46,592 B | opaque (7.995) | GPS sub-MCU |
| `GPSD:AEUS` | `AEUS` | 20260407, 12,583 POIs | **20261110, 13,365 POIs** | AES-128 | US camera DB |
| `STSD` | `DRSWSTS` | v107, 2,211,840 B | v107 (unchanged) | **obfuscated**, transpose + `0xE1`; decodes to a Lapis phrase ROM | voice DB |
| `BLES` | `DRSWBLE` | v113, 54,272 B | v113, **byte-identical** | **plaintext ARM Thumb** (6.85) | BLE module firmware |
| footer | `NMGF` | v100 | v100 | plaintext | |

From v141 to v145, the UI, DSP and GPS code changed, along with 782 more camera records. **The BLE module and its protocol did not change.**

### What's encrypted and what isn't

- The UI, DSP and GPS images are ciphertext, with entropy ≈ 8.0 and no structure. The USB updater sends them to the detector byte for byte ([USB_UPDATE.md](USB_UPDATE.md)), so each MCU's **bootloader** decrypts them. Neither the tool nor the BLE module has a key. No public tool decrypts them, and the R7 toolkit's `transpose-210` encoding does not apply.
- **`STSD` (voice DB) is only obfuscated.** It uses the R Series Tool's `OldModelDecoder`: a 2-bit-plane transpose of each 4-byte group, then subtracting `0xE1`. The tool undoes this itself before sending the data over USB. Decoding gives:
  - a Lapis speech-LSI ROM: a `55 AA` marker at `0x74`, then **245 phrase entries** at `0x80`–`0x828`
  - each entry is 8 bytes, `[07][start:u24 BE][format][end:u24 BE]`, with absolute addresses
  - a second table (probably sentences or sequences) at `0x828`–`0x2080`
  - compressed audio from `0x2080` to `0x21B94B`, where the data ends exactly
  - a 12-byte trailer that decodes to version **107** and the text `UNIDENFR`

  The phrase data isn't OKI/Dialogic ADPCM (it decodes to noise), so it's probably Lapis' own HQ-ADPCM. `tools/r8_extract.py` splits it into one file per phrase.
- The R8's GPS DB is AES-128 (`AEUS` tag; `AENZ`, `AEIL` and `AEEU` exist for other regions). It's sent to the detector still encrypted, so the key is in the UI MCU. The 12-byte trailer is plaintext: `poi_count:u32`, `version:u32` (YYYYMMDD), then the region tag. Pre-R4 databases (`LRDB`/`DFDB`/`IRDB`) are transposed with keys `0xD2`/`0xC2`/`0xE2`. Its `rseries_gpsdb.py export` refuses non-R7 models.
- **`BLES` is plaintext**. It's the firmware for the Attowave BTM10 BLE module, a Dialog DA145xx (Cortex-M0, load address `0x07FC0000`, initial SP `0x07FCF1A8`, reset `0x07FC056D`). Everything in [UNDOCUMENTED_COMMANDS.md](UNDOCUMENTED_COMMANDS.md) and the confirmed GATT table in [PROTOCOL.md](PROTOCOL.md) comes from here.
  - The GATT DB sits at `0xCCD0` (UUIDs) and `0xCD70` (`custs1` attribute table, 20-byte entries: `uuid*, uuid_len, perm, max_len, len, value*`).
  - The phone-command classifier is at `0x6288`, the BTreq→UART forwarder at `0x64d4`, and the UART-command classifier at `0x6c04`.
  - The image contains the ChaCha constant `expand 16-byte k` (`0xC4D4`). It's the Dialog SDK random-number generator, **not** firmware crypto; see below.

### R8W difference

R8W v144.113.127 adds `LSRS` (laser, v123) and `N2DS` (second DSP, v113) sections. Its `BLES` is a 1.1 MB **ESP32-C3** ESP-IDF v5.0.8 image (checksum OK). The toolkit extracts its segments. That image carries the Wi-Fi OTA code, a CA bundle, and the extra commands listed under "R8W only" in UNDOCUMENTED_COMMANDS.md.

## The ChaCha constant in `BLES`: it's the RNG, not firmware crypto

`expand 16-byte k` at `0xC4D4` is immediately followed by the ChaCha quarter-round index schedule. First come the columns `0,4,8,12 / 1,5,9,13 / …`, then the diagonals `0,5,10,15 / 1,6,11,12 / …`. The string `DA14585` sits just before it. The code that uses it:

| addr | function | what it does |
|---|---|---|
| `0x1020` | quarter-round | `a+=b; d^=a; d<<<=16; c+=d; b^=c; b<<<=12; …8; …7`, i.e. **ChaCha** (Salsa20 rotates 7/9/13/18) |
| `0x1078` | block | state = tau ‖ key[16] ‖ key[16] ‖ 0,0 ‖ 64-bit counter. Runs 10 double rounds (**ChaCha20, 128-bit key**) and writes 16 output words to `0x07FCF1C0` |
| `0x10F8` | seed(key[16]) | copies the key and zeroes the counter |
| `0x1118` | next_u32() | returns the next buffered word, generating a block when the buffer is empty |
| `0x1588` | boot init | calls `0x14A0`, which reads noise from radio registers `0x5000_2xxx` (the DA14585 TRNG), then seed(trng_bits) |
| `0x08D2` / `0x08DA` / `0x08BA` | `rand()` / `srand(u32)` / fill-32-random-bytes | wrappers registered at `0xC358` in a table that mixes ROM (`0x07F0xxxx`) and RAM (`0x07FCxxxx`) function pointers. That's how SDK6 patches the DA14585 mask-ROM BLE stack |

This is Dialog SDK6's ChaCha20 **CSPRNG** (`trng_acquire()` → `csprng_seed()` / `csprng_get_next_uint32()`). The ROM BLE stack uses it for random addresses and pairing keys and nonces. The key comes from radio noise at every boot, so there is **no static key** in the image. Nothing else references the constant.

No other crypto is present. There is no AES S-box (the DA14585 has hardware AES, which the ROM stack uses for link encryption), and no SHA, MD5, XTEA or P-256 constants. The only other table is a standard CRC-32 table (`0xC5B4`, used by `crc32()` at `0x248C`). Its single caller is the download writer at `0x7B4E`, which handles each 1024-byte block like this:
- erases a 4 KB sector of the module's SPI flash at each sector boundary (opcode `0x20`, via `0x19CC`)
- programs four 256-byte pages (`0x1BA8`)
- folds the block into a running **XOR checksum**
- for image type `0x0B` only, also computes a CRC-32

**Conclusion:** the BLE module stores the update images exactly as received and doesn't decrypt them. The USB tool doesn't either ([USB_UPDATE.md](USB_UPDATE.md)). Whatever protects `ui_nu`, `dsp_nu`, `gps_nu` and the GPS DB lives in the main MCUs' bootloaders, which aren't in the update file. `STSD` is the exception: it's merely obfuscated (above).

## Container format (as parsed by Uniden's own tool)

From `FWFileInfo.ReadNewFWFileInfo` in R Series Tool v2.27. All integers are little-endian.

1. **Header**, 12 bytes:
   - `ui_len:u24`
   - `flag:u8`: `1` means a second 12-byte header follows, with `sound_len:u32` at bytes 8–11 (models before the R4)
   - `dsp_len:u32`
   - `gps_len:u32`
2. **Legacy MCU sections**, in the order UI, DSP, GPS. Each is padded to `(len/512 + 1) × 512`, so a full extra page is added even when the length is an exact multiple. A 9-byte trailer follows: `ver:u16` (bits 0–9 version, 10–15 model id, R8 = 18), then `DRSWMAI` / `DRSWDSP` / `DRSWSUB`.
3. **Tagged sections**, until `NMGF`. Each has a 12-byte header: `tag[4]`, `00 00 00 0C`… (header size), then `len:u32`. The body depends on the tag:
   - `GPSD` / `GASD`: `len` bytes (the last 12 are the trailer), then `DRSWGDB` / `DRSWGAE`. `GASD` has 2 extra bytes before its terminator.
   - `??SD` (`STSD`, `SUSD`): `len` bytes (the last 12 are an obfuscated version trailer), then `DRSWSTS` / `DRSWSUS`. `SUSD` has 2 extra bytes.
   - everything else (`BLES`, `KEYS`, `LSRS`, `STUI`, `STDS`, `STGP`, `N2UI`, `N2DS`, `N3DS`, `N2GP`, `N3GP`): padded like the legacy sections, plus a 9-byte `ver:u16 + DRSWxxx` trailer.
   - `NMGF`: the 12-byte footer, ending with `format:u32` (R8: 100, R8W: 109). Its presence marks a "merged" file, which the tool requires before it will flash an R8 UI MCU (`REN`).

The standalone camera-DB download (`R4R8_R4WR8W_GPS_DB_*.bin`) is a bare `GPSD` body with the same 12-byte trailer.

## Reproducing

```sh
# this repo's extractor (stdlib only): sections + decoded voice DB + phrase split + BLE ELF + manifest
python3 tools/r8_extract.py --info R8_v145.113.126_db261110.bin
python3 tools/r8_extract.py R8_v145.113.126_db261110.bin out/      # out/ must be empty
# or the third-party toolkit (read its code first; it's stdlib-only)
git clone https://github.com/Ashwin-Iyer1/Uniden-Firmware-Decompilation-Tool
python3 Uniden-Firmware-Decompilation-Tool/tools/rseries.py inspect R8_v145.113.126_db261110.bin
python3 Uniden-Firmware-Decompilation-Tool/tools/rseries.py extract R8_v145.113.126_db261110.bin out/   # out/ must be empty
# BLE module analysis (this repo; needs `pip install capstone`)
python3 tools/ble_xref.py out/11-BLES.raw.bin BTreqFACT BTreqSPDD RDreqREPR
python3 tools/ble_dis.py  out/11-BLES.raw.bin 6288 6472     # phone-command classifier
python3 tools/ble_gatt.py out/11-BLES.raw.bin               # GATT table dump
python3 tools/ble_callers.py out/11-BLES.raw.bin 10f8 1118   # who calls the CSPRNG seed / next
```
