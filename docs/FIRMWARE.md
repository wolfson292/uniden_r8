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
| `Uniden R Series Tool v2.27` (Win/Mac) | USB updater, talks to the CP210x serial port | |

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
| `STSD` | `DRSWSTS` | v107, 2,211,828 B | v107 (unchanged) | opaque (7.992) | voice/sound DB |
| `BLES` | `DRSWBLE` | v113, 54,272 B | v113, **byte-identical** | **plaintext ARM Thumb** (6.85) | BLE module firmware |
| footer | `NMGF` | v100 | v100 | plaintext | |

From v141 to v145, the UI, DSP and GPS code changed, along with 782 more camera records. **The BLE module and its protocol did not change.**

### What's encrypted and what isn't

- The UI, DSP, GPS and sound images are ciphertext, with entropy ≈ 8.0 and no structure. No public tool decrypts the R8's. The R7 toolkit's `transpose-210` encoding does not apply.
- The R8's GPS DB is AES-128 (`AEUS` tag; `AENZ`, `AEIL` and `AEEU` exist for other regions). The toolkit only reads the record count from the trailer. Its `rseries_gpsdb.py export` refuses non-R7 models.
- **`BLES` is plaintext**. It's the firmware for the Attowave BTM10 BLE module, a Dialog DA145xx (Cortex-M0, load address `0x07FC0000`, initial SP `0x07FCF1A8`, reset `0x07FC056D`). Everything in [UNDOCUMENTED_COMMANDS.md](UNDOCUMENTED_COMMANDS.md) and the confirmed GATT table in [PROTOCOL.md](PROTOCOL.md) comes from here.
  - The GATT DB sits at `0xCCD0` (UUIDs) and `0xCD70` (`custs1` attribute table, 20-byte entries: `uuid*, uuid_len, perm, max_len, len, value*`).
  - The phone-command classifier is at `0x6288`, the BTreq→UART forwarder at `0x64d4`, and the UART-command classifier at `0x6c04`.
  - The image also contains the Salsa20/ChaCha constant `expand 16-byte k` (`0xC4D4`). It's a lead on how the BLE download path or the encrypted images are handled; not yet followed up.

### R8W difference

R8W v144.113.127 adds `LSRS` (laser, v123) and `N2DS` (second DSP, v113) sections. Its `BLES` is a 1.1 MB **ESP32-C3** ESP-IDF v5.0.8 image (checksum OK). The toolkit extracts its segments. That image carries the Wi-Fi OTA code, a CA bundle, and the extra commands listed under "R8W only" in UNDOCUMENTED_COMMANDS.md.

## Reproducing

```sh
# toolkit (read its code first; it's stdlib-only)
git clone https://github.com/Ashwin-Iyer1/Uniden-Firmware-Decompilation-Tool
python3 Uniden-Firmware-Decompilation-Tool/tools/rseries.py inspect R8_v145.113.126_db261110.bin
python3 Uniden-Firmware-Decompilation-Tool/tools/rseries.py extract R8_v145.113.126_db261110.bin out/   # out/ must be empty
# BLE module analysis (this repo; needs `pip install capstone`)
python3 tools/ble_xref.py out/11-BLES.raw.bin BTreqFACT BTreqSPDD RDreqREPR
python3 tools/ble_dis.py  out/11-BLES.raw.bin 6288 6472     # phone-command classifier
python3 tools/ble_gatt.py out/11-BLES.raw.bin               # GATT table dump
```
