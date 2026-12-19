# Uniden R8 — Bluetooth LE & USB protocol and firmware notes

Reverse-engineering notes for the **Uniden R8** radar detector (non-W). Most of the protocol is shared with the R4, R8W and R9.

| doc | what's in it |
|---|---|
| [docs/PROTOCOL.md](docs/PROTOCOL.md) | GATT layout, connection sequence, every notification format (alerts, telemetry, settings blob, POI list), every command the official app sends, the BLE firmware-update path |
| [docs/UNDOCUMENTED_COMMANDS.md](docs/UNDOCUMENTED_COMMANDS.md) | the command whitelist in the R8's BLE module: `BTreqSPDD`, `BTreqRNSD` and `BTreqFACT` (never sent by the app), the internal module⇄MCU UART vocabulary, and the R8W-only extras |
| [docs/SETTINGS.md](docs/SETTINGS.md) | all 216 settings, with write index (`BTreqSETC:<i>=<v>`), read offset in the settings blob, and values |
| [docs/FIRMWARE.md](docs/FIRMWARE.md) | where to download firmware, container layout of R8 v141 vs v145, what's encrypted, how the BLE module image was analysed |
| [docs/USB_UPDATE.md](docs/USB_UPDATE.md) | the USB (CP210x serial) protocol of Uniden's R Series Tool: beacon/handshake, every 3-letter command, firmware/voice/camera-DB transfer, the raw settings NV block and its bit map |
| [docs/PRIOR_ART.md](docs/PRIOR_ART.md) | review of 7 other GitHub projects on this protocol: where they agree, where they contradict each other, and gaps |

## Where the information comes from
1. The official **Uniden R/TACH** Android app (`com.uniden.rtach` 1.0.14), decompiled.
2. The **BLE module firmware** inside Uniden's R8 update file. Its `BLES` section is plaintext Cortex-M0 code for the Attowave BTM10 (Dialog DA145xx) module, disassembled here. It holds the authoritative GATT table and the command whitelist.
3. Uniden's **R Series Tool** v2.27 USB updater (Windows .NET build), decompiled. Source for the USB protocol, the container format and the voice-DB obfuscation.
4. Published packet captures and notes from other projects (see PRIOR_ART.md).

**Nothing here has been tested on a live detector yet.** Statements are marked by source: app, firmware, USB tool, or capture.

## Quick facts
- Two custom services:
  - Data `18424398-7cbc-11e9-8f9e-2a86e4085a59`, five characteristics `Data_1..5` = settings, settings2, POI, alert, telemetry.
  - Command `1842467c-7cbc-11e9-8f9e-2a86e4085a59`, write `2c86686a…`, notify `5987b4ef…`.
- Commands are plain ASCII, `BTreq<CMD>:<args>`, sent as Write Without Response. Replies are `RDrespACK` / `RDrespNAK` / `RDrpt<CMD>:…`.
- Alerts and telemetry are `&`/`,`-separated ASCII. Settings and POI data are binary.
- There's no app-level authentication. The link itself must be bonded.

## Tools
Python 3. The BLE tools need `pip install capstone`.
- `tools/r8_extract.py <update.bin> <outdir>`: stdlib-only extractor for R-series update files. It writes every section, plus the image the USB tool actually sends. It also decodes version and model trailers and de-obfuscates the voice DB, splitting it into its 245 phrases. It parses the camera-DB trailer, wraps the BLE module image as an ARM ELF, and writes `manifest.json`. `--info` just prints the table.
- `tools/old_decoder.py in out <keyhex>`: Uniden's transpose-and-subtract de-obfuscation (`e1` for voice DBs).
- `tools/nv_layout.py UserSettingR8.cs v144`: generates the USB settings-NV bit map from the decompiled R Series Tool.
- `tools/dump_settings.py R.json Category.json`: regenerates SETTINGS.md from the app's assets.
- `tools/ble_gatt.py BLES.bin`: dumps the GATT table from the module firmware.
- `tools/ble_xref.py BLES.bin <string>…`: finds the code that references a string.
- `tools/ble_dis.py BLES.bin <start> <end>`: Thumb disassembly with string annotations.

To get the `BLES` section, run `tools/r8_extract.py`. [Ashwin-Iyer1/Uniden-Firmware-Decompilation-Tool](https://github.com/Ashwin-Iyer1/Uniden-Firmware-Decompilation-Tool) (`tools/rseries.py extract`) also works. See FIRMWARE.md.

## Legal / scope
- **No Uniden firmware, app/tool binaries or decompiled source are in this repo.** Download them from Uniden.
- This is for interoperability with hardware you own. Radar detectors are illegal in some places; know your local law.
- Not affiliated with Uniden.
