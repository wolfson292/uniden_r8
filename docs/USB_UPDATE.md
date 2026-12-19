# USB protocol: Uniden R Series Tool ⇄ R8

The R8's USB port is a **Silicon Labs CP210x USB-UART bridge**. Windows uses the bundled VCP driver; macOS opens `/dev/cu.SLAB_USBtoUART`. Uniden's **R Series Tool** talks to the detector's bootloader and service monitor through it. The tool does:
- firmware and DB updates
- reading versions
- backing up and restoring the user-settings NV block
- reading user marks and mute memories

Everything here comes from static analysis of **R Series Tool v2.27**, downloaded from `https://www.uniden.info/download/files/`. The analysis covered:
- **Windows** (`Uniden R Series Tool v2.27 Setup.zip` → MSI → .NET Framework 4 assembly `Uniden_R_Series_Tool.exe`), decompiled with ILSpy. The decompile is clean because the code isn't obfuscated.
- **macOS** (`…v2.27_MAC.zip` → `.pkg` → universal x86_64/arm64 Objective-C app, bundle id `atowave.downloader`). This is a native port by the same vendor, Attowave, which also makes the BLE module. It keeps its command bytes inline rather than as strings, so the protocol below is taken from the Windows build. The Mac binary only confirms the port name.

The tool's binaries and decompiled source are **not** in this repo.

> **Status:** derived from the tool's code, not from a USB capture. Timeouts and retry counts are the tool's own values.

## Physical layer and session start

| | |
|---|---|
| idle / discovery | **4800 baud, 8N1**, no flow control |
| transfer | **115200 baud, 8N1** |
| byte order | **little-endian** for every multi-byte integer and float (unlike BLE, which uses big-endian hex floats) |
| checksum | 1 byte, **XOR of all payload bytes** |
| ACK / NAK | `0x06` / `0x15` |

The tool never asks the R8 to enter USB mode. When the detector is plugged into USB it **beacons `0xFD` repeatedly at 4800 baud**. The tool's connection monitor treats a missing beacon for more than 1 s as "disconnected".

Every operation starts with the same handshake (`UARTCommUtils.BeaconComm`):

```
host: open port @4800, wait ≤500 ms for 0xFD
host → FE FE FE                      beacon response (three times)
host: reopen port @115200
host → "SYN"        R8 → "SYN"       (≤200 ms)
host → <3-byte command>
```

Each command is one transaction. The tool repeats the beacon handshake before every command.

There's also an unused **`BB 45 76`** "enter download mode" constant (`enterDloadModeCmd`). Its sender, `EnterDownloadModeCTypeDevice()`, is a stub that returns `false`. It was probably meant for a future USB-C model that doesn't beacon on its own.

## Command set

All commands are 3 ASCII bytes.

| cmd | purpose | R8 reply / notes |
|---|---|---|
| `SWV` | read **UI** (main MCU) version | 16-bit word: bits 0–9 = version, bits 10–15 = **model id** (R8 = 18, R8 NZ/IL/EU = 19/20/21, R8W = 28, R4 = 14) |
| `VDF` | read DSP version | bits 0–9 |
| `VSF` | read GPS sub-MCU version | bits 0–9 |
| `VVR` | read voice DB version | bits 0–9 = version, bits 10–15 = **voice IC** (`0x0000` Nuvoton, `0x5400` Lapis-1 → `STSD` section, `0xA800` Lapis-2 → `SUSD`) |
| `VBD` | read GPS DB version | 32-bit `YYYYMMDD` |
| `VLE` | read BLE module version | bits 0–9 |
| `UWS` | flash **UI** MCU | replies with the 3-byte MCU ID; R8 US = `REN` |
| `DSW` | flash **DSP** MCU | MCU ID `M0A` (`4D 30 41`) |
| `FSW` | flash **GPS** MCU | MCU ID `M0@` (`4D 30 40`). The tool also sends `DSW` straight after `FSW`; the source calls this "Tom's bug" |
| `LEW` | flash **BLE** module (relayed by the main MCU) | MCU ID `M0B` (`4D 30 42`) |
| `VWU` | write voice DB | see below |
| `DBW` | write GPS (camera) DB | R8 replies `RDY` (AES-128 DB) |
| `USR` / `USW` | read / write user-settings NV block | see [NV block](#user-settings-nv-block-usr--usw) |
| `UMR` | read user marks | `count:u32`, then per mark `lat:f32, lon:f32` |
| `MMR` | read mute memories | `count:u32`, then per entry `lat:f32, lon:f32, freq_MHz:u16` |
| `AMR` | read auto-mute memories | as `MMR`, plus `hits:u8` |
| `LEG` / `LES` | get / set Wi-Fi AP (R8W only) | length-prefixed SSID, then the passkey |
| `CLR` | erase the target flash (BLE and GPS DB only) | R8 sends `0x15` while busy, then `0x06` |
| `END` | end a transfer | |
| `DEN` | end the whole download session | host then sends a 4-byte result (`00 00 00 00`) |

UI MCU IDs by region: `REN` = R8 US, `REP` = R8 NZ, `REO` = R8 IL, `REQ` = R8 EU. The tool calls the R8 a "Nuvoton UI + Lapis voice" design. A `REN` reply is accepted only from a *merged* (`NMGF`-terminated) update file.

### Version read (`SWV` `VDF` `VSF` `VVR` `VBD` `VLE`)

```
host → cmd          R8 → "DAT"      (≤300 ms; ≤1 s for VVR)
host → 06           R8 → value      (2 bytes; 4 for VBD)
host → value        (echoed back)
R8 → 06
host → "END"        R8 → 06
```

### Firmware image write (`UWS` `DSW` `FSW` `LEW`)

```
host → cmd               R8 → MCU ID (3 bytes, ≤500 ms)
host → 06                R8 → "RDY"  (≤1.2 s)
host → 00 00 <pages:u16>  R8 → echoes 4 bytes; host checks bytes 2–3
host → 06                (or 15 and abort if the echo differs)
[LEW only] host → "CLR"   R8 → 15… until 06 (≤3 s each); host → 06
R8 → 06
repeat for page = 0..pages-1:
    host → <page:u16>               R8 → 06      (≤200 ms, 3 retries)
    host → <page data> <xor>        R8 → 06      (≤2.5 s, 3 retries)
host → "END"             R8 → 06     (≤1 s), then wait 500 ms while the MCU reboots
```

Page size is **512 bytes** for UI/DSP/GPS and **1024** for BLE. Page count = `section_length / page_size`. UI/DSP/GPS lengths are rounded up to the next multiple of 512 bytes, plus one more page when the length is already a multiple.

**The image bytes are sent exactly as they appear in the `.bin`.** The tool has no key and no decryption for `ui_nu`, `dsp_nu`, `gps_nu` or `BLES`. The `BLES` image is plaintext and the BLE module stores it as-is (see [FIRMWARE.md](FIRMWARE.md)). The other three are ciphertext that each MCU's **bootloader** must decrypt while flashing. So the only route to the plaintext main firmware is a bootloader dump: SWD on the Nuvoton parts, or a glitch.

### Voice DB write (`VWU`)

```
host → "VWU"            R8 → "SYN"  (≤1 s)
host → "SYN"            R8 → "RDY"
host → <pages:u16>      R8 → echo;  host → 06;  R8 → 06
repeat: host → <1024 decoded bytes> <xor>   R8 → 06 (≤3 s, 3 retries)   (no page index)
host → "END"            R8 → 06
```

The section is chosen by the voice IC reported by `VVR`. The R8 uses `STSD` (Lapis-1). **The tool de-obfuscates every 1024-byte page before sending it**, using the scheme it calls `OldModelDecoder`:
- each 4-byte group is a 2-bit-plane transpose
- then the key **`0xE1`** (225) is subtracted from every byte

This is the same scheme and key that [Ashwin-Iyer1/Uniden-Firmware-Decompilation-Tool](https://github.com/Ashwin-Iyer1/Uniden-Firmware-Decompilation-Tool) applies to the R7's Nuvoton sound image. That toolkit treats the R8's `STSD` as opaque, but the same key works on it:
- `tools/old_decoder.py STSD.bin out.bin e1` gives a Lapis speech-ROM image: a `55 AA` header and a phrase table of `[format][24-bit address]` entries.
- The section's 12-byte trailer (`54 03 A8 FD …`) decodes to version **107** plus the marker `UNIDENFR`.

See [FIRMWARE.md](FIRMWARE.md).

### GPS DB write (`DBW`)

```
host → "DBW"            R8 → "RDY"   (AES-128 DB expected; old models answer RDY or RDA)
host → <poi_count:u16>  R8 → echo;  host → 06
host → <version:u32>    R8 → echo;  host → 06        (YYYYMMDD, e.g. 20261110)
host → <pages:u16>      R8 → echo;  host → 06
host → "CLR"            R8 → 15… until 06 (≤1 s each)
host → "END"            R8 → "RDY"
repeat: host → <128 bytes> <xor>      R8 → 06 (≤1 s, 3 retries)
host → "END"            R8 → 06
```

`AEUS`/`AENZ`/`AEIL`/`AEEU` databases are sent **still AES-encrypted**, so the R8's UI MCU holds the AES key. The old `LRDB`/`DFDB`/`IRDB` databases, used by models before the R4, are transposed with keys `0xD2` (US), `0xC2` (NZ) and `0xE2` (IL), and the tool decodes those before sending.

### Session end (`DEN`)

After all steps, successful or not, the tool sends `DEN`. It expects `06`, then sends `00 00 00 00` (the result) and expects `06` again.

### Update order and version policy

UI → DSP → GPS → voice DB → GPS DB → BLE. A section is flashed when the detector's version **differs** from the file's, so the tool allows downgrades. **Recovery Mode** (a checkbox) forces every section regardless of version. Each section is retried up to 3 times.

Before flashing, the tool checks every MCU: it sends each `xxW` command, reads the MCU ID, and aborts with `FAIL_UNKNOWN_MCU_ID` if any ID doesn't match the connected model.

## User-settings NV block (`USR` / `USW`)

```
USR:  host → "USR"     R8 → "DAT" (≤3 s);  host → 06
      R8 → <len:u16>;  host → 06
      R8 → <len bytes> <xor>;  host → 06
      R8 → "END";  host → 06
USW:  host → "USW"     R8 → "DAT"
      host → <len:u16>                  R8 → 06
      host → <len bytes> <xor>          R8 → 06
      host → "END"                      R8 → 06
```

The block is the detector's raw settings NV image, at least 257 bytes. The tool does a read-modify-write:
- It reads the block.
- It clears only the bits marked in a per-version 256-byte mask, `userNVDataPos`.
- It ORs in the new values.
- It sets **byte 256 = Memory Quota**.
- It writes the whole block back.

The block is read as 32-bit words, numbered 0 onward, each made of 4 little-endian bytes:

| word | name in the tool | contents |
|---|---|---|
| 0 | `HEADER` | not written by the tool |
| 1 | `GPS` | speed thresholds, display |
| 2–8 | `RD_1`…`RD_7` | radar, display, sound and dimming options |
| 9–13 | `USR_K_BLK1..5` | the five user K-band block filters |
| 14–16 | `CONST_K_BLK1..3` | the three factory K-band block filters |
| 17–18 | `RD_8`, `RD_9` | more options |
| 19–22 | `KA_BLK1_1/2`, `KA_BLK2_1/2` | the two Ka-band block filters |

Each block filter packs an operating mode, a raw strength threshold, a direction and a min/max frequency:
- **Modes:** `0` level, `1` weak, `2` max, `3` mute, `4` low priority, `7` off, `8`–`23` level 0.5–8.0.
- **Directions:** `0` front, `1` rear, `2` side, `3` none.
- **Frequency ranges:** K is limited to 23 900–24 250 MHz, Ka to 33 399–35 701 MHz.

The strength thresholds map to the detector's raw RF power scale:
- **Highway levels:** 1–7 = 57, 71, 84, 99, 111, 123, 136 (half-steps in between).
- **City levels:** 99–140.

### Bit map: R8 UI firmware v144 and later (applies to v145)

Generated by `tools/nv_layout.py` from the tool's v144 decoder and cross-checked against its encoder: 88 of 89 fields agree. "Bits" counts from bit 0 of the little-endian 32-bit word, so byte offset = word × 4 + bit ÷ 8.

| word | byte offset | bits | setting (v144) |
|---|---|---|---|
| 1 | 4 | 0–4 | *(packed/scaled value, see below)* |
| 1 | 4 | 5–7 | `LEFT_DISPLAY` |
| 1 | 5 | 8–12 | *(packed/scaled value, see below)* |
| 1 | 5 | 13 | `RLC_ENABLE` |
| 1 | 5 | 14 | `SPEED_CAMERA_ENABLE` |
| 1 | 6 | 16–20 | *(packed/scaled value, see below)* |
| 1 | 6 | 21 | `DST_ENABLE` |
| 1 | 6 | 23 | `SPEED_UNIT` |
| 1 | 7 | 24–28 | *(packed/scaled value, see below)* |
| 1 | 7 | 29 | `K_POP_ENABLE` |
| 1 | 7 | 30 | `VEHICLE_BATT_SAVER_ENABLE` |
| 2 | 8 | 0–3 | `MAIN_VOLUME` |
| 2 | 8 | 4–6 | `MAIN_DIM_SET` |
| 2 | 9 | 8 | `SELF_TEST_ENABLE` |
| 2 | 9 | 9 | `LOW_BATT_WARNING_ENABLE` |
| 2 | 9 | 10 | `BACKLIGHT_MODE` |
| 2 | 9 | 11 | *(packed/scaled value, see below)* |
| 2 | 9 | 15 | `GPS_ENABLE` |
| 2 | 10 | 17 | `KA_POP_ENABLE` |
| 2 | 10 | 18 | `LASER_ENABLE` |
| 2 | 10 | 19 | `KA_BAND_ENABLE` |
| 2 | 10 | 20 | `K_BAND_ENABLE` |
| 2 | 10 | 21 | `X_BAND_ENABLE` |
| 2 | 10 | 22 | `VOICE_ENABLE` |
| 2 | 10 | 23 | `KA_FILTER_ENABLE` |
| 2 | 11 | 24 | `TSF_ENABLE` |
| 2 | 11 | 25 | `ALL_THREAT_DISPLAY_ENABLE` |
| 2 | 11 | 26–28 | `BACKGROUND_COLOR` |
| 2 | 11 | 29–30 | `KA_NARROW` |
| 3 | 12 | 0 | `KA_SEG1` |
| 3 | 12 | 1 | `KA_SEG2` |
| 3 | 12 | 2 | `KA_SEG3` |
| 3 | 12 | 3 | `KA_SEG4` |
| 3 | 12 | 4 | `KA_SEG5` |
| 3 | 12 | 5 | `KA_SEG6` |
| 3 | 12 | 6 | `KA_SEG7` |
| 3 | 12 | 7 | `KA_SEG8` |
| 3 | 13 | 8–10 | `KA_SENSITIVE` |
| 3 | 13 | 11 | `KA_SEG9` |
| 3 | 13 | 14–15 | *(packed/scaled value, see below)* |
| 3 | 14 | 16–18 | `K_SENSITIVE` |
| 3 | 14 | 19–21 | `X_SENSITIVE` |
| 3 | 14 | 23 | `MRCD_ENABLE` |
| 3 | 15 | 24–26 | `AUTO_MUTE_VOLUME` |
| 3 | 15 | 27–28 | `PRIORITY_MODE` |
| 3 | 15 | 29 | `KA_FREQ_VOICE` |
| 3 | 15 | 30 | `MUTE_MEM_BAND_OPTION` |
| 4 | 17 | 8–11 | `KA_BAND_ALERT_TONE` |
| 4 | 17 | 12–15 | `LASER_ALERT_TONE` |
| 4 | 18 | 16–19 | `K_BAND_ALERT_TONE` |
| 4 | 18 | 20–23 | `X_BAND_ALERT_TONE` |
| 4 | 19 | 24–26 | `AUTO_DIM_SET_DIM_BRIGHTNESS` |
| 4 | 19 | 27–29 | `AUTO_DIM_SET_BRIGHT_BRIGHTNESS` |
| 4 | 19 | 30 | `AUTO_DIM_SET_MODE_SELECT` |
| 5 | 20 | 0–2 | `MRCD_ARROW_COLOR` |
| 5 | 20 | 3–5 | `KA_BAND_ARROW_COLOR` |
| 5 | 20 | 6 | `MRCD_QRIDE_ENABLE` |
| 5 | 20 | 7 | `MENU_MODE` |
| 5 | 21 | 8–10 | `X_BAND_ARROW_COLOR` |
| 5 | 21 | 11–13 | `K_BAND_ARROW_COLOR` |
| 5 | 21 | 15 | `AUTO_MUTE_MEM_BAND_OPTION` |
| 5 | 22 | 16–18 | `DARK_MODE_BRIGHTNESS` |
| 5 | 22 | 21 | `AUTO_MUTE_MEM_ENABLE` |
| 5 | 22 | 22–23 | `K_NARROW` |
| 5 | 23 | 24–27 | `MRCD_ALERT_TONE` |
| 5 | 23 | 28–30 | `KA_BAND_BOGEY_TONE` |
| 6 | 24 | 0 | `REAR_K_BAND_MUTE_ENABLE` |
| 6 | 24 | 1–4 | `QRIDE_VOLUME` |
| 6 | 24 | 5–7 | `SPEED_CAMERA_ALERT_RANGE` |
| 6 | 25 | 8–11 | `REAR_K_ATTENUATION` |
| 6 | 25 | 12 | `HEARTBEAT_ICON_ENABLE` |
| 6 | 25 | 13 | `K_FILTER_ENABLE` |
| 6 | 25 | 15 | `BLUETOOTH_MODE` |
| 6 | 26 | 16–19 | `MRCD_COLOR` |
| 6 | 26 | 20–23 | `KA_BAND_COLOR` |
| 6 | 27 | 24–27 | `X_BAND_COLOR` |
| 6 | 27 | 28–31 | `K_BAND_COLOR` |
| 7 | 28 | 0–3 | `GATSO_COLOR` |
| 7 | 28 | 4–6 | `GATSO_ARROW_COLOR` |
| 7 | 29 | 8 | `GATSO_ENABLE` |
| 7 | 29 | 9–10 | *(packed/scaled value, see below)* |
| 7 | 29 | 11 | `POI_PASSCHIME` |
| 7 | 29 | 12–15 | `GATSO_ALERT_TONE` |
| 7 | 30 | 16–17 | `DETECTION_MODE` |
| 7 | 30 | 18–19 | `ALERT_DISPLAY` |
| 7 | 30 | 20–23 | *(packed/scaled value, see below)* |
| 7 | 31 | 24–27 | `AUTO_DIM_SET_BRIGHT_TIME` |
| 7 | 31 | 28–31 | `AUTO_DIM_SET_DIM_TIME` |
| 8 | 32 | 0–3 | `K_BAND_BOGEY_LEVEL` |
| 8 | 34 | 16 | `LASER_GUN_ID_ENABLE` |
| 8 | 35 | 24–26 | `K_BAND_BOGEY_TONE` |
| 8 | 35 | 27–28 | `MAIN_DISPLAY` |
| 17 | 69 | 15 | `LASER_GUN_ID_VOICE_ENABLE` ⚠ tool bug, see below |
| 17 | 70 | 16 | `ALERT_TEMPORARY_VOLUME` |
| 17 | 70 | 17–20 | `AUTO_MUTE_ALERT_LEVEL` |
| 17 | 71 | 24–27 | `REAR_X_ATTENUATION` |
| 17 | 71 | 28–31 | `REAR_KA_ATTENUATION` |

The fields shown as *packed/scaled value* hold values the tool multiplies or combines across fields, so they aren't plain bit-field reads:
- Speed thresholds are stored in 5 or 10 mph/kph steps, depending on `SPEED_UNIT`.
- `AUTO_CITY_SPEED`, `RLC_QRIDE`, `QRIDE_MODE`, `LIMIT_SPEED_MODE` and `GMT` are among these.
- All the K/Ka block-filter sub-fields are in words 9–16 and 19–22.

**Tool bug: Laser Gun ID Voice.** The v144 decoder reads `LASER_GUN_ID_VOICE_ENABLE` from word 17 bit 15. The encoder writes `(value << 7) & 0x01`, which is always 0. So **any settings write from R Series Tool v2.27 turns "Laser Gun ID Voice" off** on an R8 running v144 or later. Set it again from the detector menu or the app afterwards.

## Relation to the BLE protocol

USB and BLE reach the same settings through different paths:
- **USB** reads and writes the **raw NV block** directly through the bootloader/service monitor.
- **BLE** goes through the main firmware's `BTreqSETC:<index>=<value>` interpreter and its one-byte-per-setting `Data_1` blob ([PROTOCOL.md](PROTOCOL.md)).

The USB side offers no command-level equivalent of the undocumented BLE commands. USB can, however, **read** mute memories, auto-mute memories and user marks in bulk, which BLE can't. The tool's "Store to unit" button for GPS data is an empty handler in v2.27; it only *reads* those lists.

## Reproducing

```sh
# Windows build → .NET decompile (needs 7-Zip and ILSpy's ilspycmd)
7zz x "Uniden R Series Tool v2.27 Setup.msi" -omsi
7zz x msi/_A6BB79A707799E1AE076BDF7DFA06877 -ocab      # the CAB; largest .NET PE = Uniden_R_Series_Tool.exe
ilspycmd -p -o src cab/<largest .NET PE>
# protocol: src/Uniden_R_Series_Tool/{UARTCommUtils,FWDloadFormat,FWUpdate,ReadRDVersionInfo,FWFileInfo}.cs
python3 tools/nv_layout.py src/Uniden_R_Series_Tool/UserSettingR8.cs v144
python3 tools/r8_extract.py R8_v145.113.126_db261110.bin out/   # out/04-STSD.decoded.bin + out/04-STSD-phrases/
```
