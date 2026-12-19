# Uniden R8 / R-series BLE protocol (from the official R/TACH Android app)

Sources:
- The official Android app `com.uniden.rtach` **1.0.14 (versionCode 31)**, decompiled with jadx. File references like `helper/Constant.java` are to `com/uniden/rtach/…` in that decompile.
- The R8's own **BLE-module firmware** (the `BLES` section of `R8_v145.113.126_db261110.bin`), disassembled. See [FIRMWARE.md](FIRMWARE.md).
- Published captures from other projects, summarised in [PRIOR_ART.md](PRIOR_ART.md).

All of this is static analysis. I have not tested anything against a live R8. Commands found only in the firmware are covered in **[UNDOCUMENTED_COMMANDS.md](UNDOCUMENTED_COMMANDS.md)**.

The app is plain Kotlin with no native libraries and no obfuscation. **The protocol is almost entirely ASCII text over GATT. There is no app-level authentication, encryption or session key.**

## 1. Models / discovery

The model comes from a substring of the advertised name. The part before `@` is the model (`R8@…`). See `data/model/RadarDetectorEnum.java:26-35`.

| name token | code | type | Wi-Fi | RSSI scale |
|---|---|---|---|---|
| R4 / R4NZ / R4IL | 4/5/6 | dashboard, BT | no | 1–5 |
| R4W | 14 | dashboard, BT+Wi-Fi | yes | 1–5 |
| **R8** / R8NZ / R8IL | 8/9/10 | dashboard, BT | no | **1–8** |
| **R8W** | 18 | dashboard, BT+Wi-Fi | yes | 1–8 |
| R9 | 22 | custom-installed, BT | no | 1–5 |
| R9W | 32 | custom-installed, BT+Wi-Fi | no* | 1–5 |

\* The enum's Wi-Fi flag is `false` for R9W even though its type says Wi-Fi.

Device Information:
- `2A26` (Firmware Revision String) is parsed for a `REV` header to get the hardware revision.
- `2A28` (Software Revision) holds the firmware version.
- The module firmware also contains `BTM10` and `ATTOWAVE`. Captures show `2A24` (Model Number) = `BTM10` and `2A29` (Manufacturer) = `ATTOWAVE` on an R8. The radio is an Attowave BTM10 module built on a Dialog DA145xx SoC.
- The name-matching table in the module (`R4`, `R4NZ`, `R4IL`, `R8`, `R8NZ`, `R8IL`, `R9`) is identical across models. The same module image ships in every R8 firmware.

## 2. GATT layout (`helper/Constant.java`)

| constant name in app | UUID | use |
|---|---|---|
| service 1 | `1800` Generic Access | — |
| service 2 | `1801` Generic Attribute | — |
| service 3 | `180A` Device Information | `2A26` read → hw revision (`REV…`); `2A28` read → **firmware version string** |
| **service 4** "settings / data" | `18424398-7cbc-11e9-8f9e-2a86e4085a59` | settings blob, POI list, firmware data pipes |
| **service 5** "command" | `1842467c-7cbc-11e9-8f9e-2a86e4085a59` | command write + response notify |

The table below is confirmed against the GATT table in the module firmware (Dialog `custs1` attribute database at BLES offset `0xCD70`). Each characteristic also has a 0x2901 user-description string, shown in the last column.

| app name | UUID | service | max len | properties | firmware desc | payload |
|---|---|---|---|---|---|---|
| `SETTINGS_1` | `2d86686a-53dc-25b3-0c4a-f0e10c8dee20` | 4 | 240 | read, write-no-rsp, notify | `Data_1` | **binary settings blob** |
| `SETTINGS_2` | `5a87b4ef-3bfa-76a8-e642-92933c31434f` | 4 | 240 | read, write-no-rsp, notify | `Data_2` | ? (the app never parses it) |
| `SETTINGS_3` | `15005991-b131-3396-014c-664c9867b917` | 4 | 240 | read, write-no-rsp, notify | `Data_3` | binary POI list |
| `ALERT` | `6eb675ab-8bd1-1b9a-7444-621e52ec6823` | 4 | 240 | read, write-no-rsp, notify | `Data_4` | ASCII alert frame |
| `ETC_DATA` | `6c290d2e-1c03-aca1-ab48-a9b908bae79e` | 4 | **64** | read, write-no-rsp, notify | `Data_5` | ASCII telemetry frame |
| `WRITE_COMMAND` | `2c86686a-53dc-25b3-0c4a-f0e10c8dee20` | 5 | 240 | **write-no-rsp only** | `Command` | ASCII `BTreq…` / `BTdn…` |
| `READ_COMMAND` | `5987b4ef-3bfa-76a8-e642-92933c31434f` | 5 | 240 | read, notify | `Response` | ASCII `RDresp…` / `RDrpt…` |

Notes:
- Service 4 is a set of five generic data pipes, `Data_1`…`Data_5`. In normal operation they carry settings, POIs, alerts and telemetry. During a firmware update the same five characteristics take the 240+240+240+240+64 = 1024-byte blocks; their max lengths match exactly.
- `setWriteType(1)` on Android is `WRITE_TYPE_NO_RESPONSE`. Every command goes out as **Write Without Response**, which matches the module's permissions.
- Command UUIDs differ from data UUIDs by one hex digit (`2c86…` vs `2d86…`, `5987…` vs `5a87…`).
- **Security:** the ATT permission bits decode as plain "enabled" with no encryption flag. The 3-bit Dialog SDK6 field reading is my inference. Captures in the prior art still show that **bonding is required** on a real R8: it only advertises while in pairing mode, or while bonded and idle. Expect to pair once from the detector's menu.

## 3. Connection sequence (`helper/BluetoothManager*.java`)

1. `connectGatt(autoConnect=false, TRANSPORT_LE)`. The app retries up to 3 times, 300 ms apart. It calls `requestConnectionPriority(HIGH)`.
2. On connect it waits 500 ms, then calls `requestMtu(512)`.
3. On MTU change it waits 500 ms. It runs `discoverServices()` only if the bond state is BONDED or NONE, and skips discovery while bonding is in progress. The app never calls `createBond()`, so any pairing comes from the OS when the device demands it.
4. After discovery:
   - It enables CCCD notifications on SETTINGS_1 and SETTINGS_2 and reads both.
   - It enables notifications on READ_COMMAND and reads it.
   - A coroutine then walks every characteristic. It reads ALERT, ETC, SETTINGS_1, SETTINGS_3, READ_COMMAND, `2A26` and `2A28`, about 100 ms apart. It enables notifications on ALERT, ETC, SETTINGS_3 and READ_COMMAND, with extra 500 ms and 1000 ms delays.
5. There is no handshake or authentication. Data starts flowing once notifications are on.

The detector serves **one app connection at a time**.

## 4. Notifications (detector → phone)

Every payload except SETTINGS_1 and SETTINGS_3 is decoded as UTF-8 text. `"0&0&0&0"` means idle/empty and is ignored on ALERT, ETC, SETTINGS_1, `2A26` and `2A28`.

### 4.1 ALERT: `6eb675ab…` (`helper/AlertDataConverter.parseAlertBandData`)

```
slot0 & slot1 & slot2 & slot3 [& slot4 … slot7]
```
Each slot is either `0` (empty) or 9 comma-separated fields:

| # | field | meaning |
|---|---|---|
| 0 | `alert_detected_flag` | `0` = empty slot |
| 1 | `alert_id` | hex. `2` = laser **TP (jammer) active** (`getLaserTpJammingEnableStatus`) |
| 2 | `alert_type` | `X`, `K`, `KA`, `MRCD`, `MRCT`, `RT3`/`RT4` (shown as "Gatso"), `LASER`, `K POP`, `Ka POP` |
| 3 | `rssi_level` | R8/R8W 1–8, other models 1–5. LASER is always shown at max |
| 4 | `raw_value` | raw strength (not used by UI) |
| 5 | `info` | radar: frequency string (GHz, e.g. `24.125`). Laser: gun code (below) |
| 6 | `dir_type` | `F` front, `S` side, `R` rear, `0` none |
| 7 | `mute_type` | 1 Not muted, 2 Muted, 3 Mute Memory, 4 Auto Mute Memory, 5 Blocked Mute, 6 Quiet Ride Mute |
| 8 | `rcv_mode_status` | receive-mode status |

- Slot 0 is the **priority alert**; later slots are secondary alerts.
- If slot 4 is byte-identical to slot 0, slot 4 is skipped.
- On custom-installed models (R9/R9W) the slot position sets direction: slots 1–3 = front head, 5–7 = rear head, 0 and 4 take field 6.

Laser `info` codes: 0 Generic, 1 LTI 20/20, 2 Stalker, 3 RIEGL, 4 Laser Ally, 5 Kustom, … 10 TraffiPat, 11 TruSpeed S, 12 Stealth, 13 TruCam, 14 XLR, 15 DragonEye Compact, 16 DragonEye Full-Size, 17 PoliScan, 18 Traffistar S350, 19 Vitronic PoliScan. Codes 6–9 were lost to a decompiler failure. Recover them from `AlertDataConverter.getBandFrequency` in fallback mode if needed.

### 4.2 ETC_DATA: `6c290d2e…` (`parseETCData`)

```
voltage & poi & gps & warning & scanDoneCount & wifiStatus & autoBrightness
```
| slot | content |
|---|---|
| 0 | `voltage` (vehicle voltage string) |
| 1 | `0`, or `poiType,poiDistance,poiLimitSpeed` (red-light/speed camera ahead; distance in ft or m per the Speed Unit setting) |
| 2 | `0`, or `gpsHeading,currentSpeed,altitude,gpsStatus` |
| 3 | `warning` |
| 4 | `scanDoneCount` |
| 5 | `radarWiFiStatus` (W models) |
| 6 | `autoBrightnessStatus` |

### 4.3 SETTINGS_1: `2d86686a…`, binary settings blob

- Each setting sits at byte offset `read_index` from the app's table. A setting with `byte_value == 2` is a **big-endian uint16** at `[read_index, read_index+1]`. Every 2-byte setting is a K/Ka filter frequency in **MHz**.
- `0xFF` means not supported or not connected. For Laser and Laser TP this means "no ALP/TP attached" (`setSettingsToLocalWhen0xFF`).
- `blob[0]` is Basic(0)/Expert(1) mode. `blob[1]` is City mode: 0 Highway, 1 City, 2 Auto, 3 Advanced.
- The blob is re-read and re-notified after any setting changes.
- The app skips the blob while a firmware update is running.

The full table is in **[SETTINGS.md](SETTINGS.md)**: 216 settings, generated from `assets/R.json` and `assets/Category.json`. `read_index` runs 0–238.

### 4.4 SETTINGS_3: `15005991…`, POI / camera / user-mark list (binary)

The app hex-encodes the bytes, then splits them into records keyed by a leading type byte:

| type | record len | layout (big-endian) |
|---|---|---|
| `00` | — | none / end. A value of `0000` means empty |
| `01` speed camera | 13 B | `01 ?? lat:f32 lng:f32 heading:i16 speedLimit:u8` |
| `02` red-light camera | 12 B | `02 ?? lat:f32 lng:f32 heading:i16` |
| `03` user mark | 10 B | `03 ?? lat:f32 lng:f32` |

Byte 1 is skipped by the parser; its meaning is unknown. lat/lng are IEEE-754 float32.

### 4.5 READ_COMMAND: `5987b4ef…`, command responses and reports

| prefix | meaning |
|---|---|
| `RDrespACK` / `RDrespNAK[:code]` | ack/nak for the last command (Wi-Fi update NAK codes map to error text in `Utils.getErrorMessageWiFiUpdate`) |
| `RDrptSETC` | a setting changed (on the device) |
| `RDrptMUTE` | mute on/off |
| `RDrptMMEM` | mute-memory add/delete happened |
| `RDrptUMRK` | user mark add/delete happened |
| `RDrptRLCD` / `RDrptSPDD` / `RDrptRNSD` | red-light / speed-cam / both deleted |
| `RDrptNMSG` | notify message |
| `RDrptWIAP:<ssid>` | W models: Wi-Fi AP the detector is joined to |
| `RDrptDURL` | download URL report |
| `RDrptDSTS:<pct>` | Wi-Fi firmware download progress |
| `RDrptDEND:1` / `:0` | download ok / failed |
| `RDrptWSTS:<a>,<b>` | flash-write progress (`b` = percent, `a` = stage) |
| `RDrptWEND:1` / `:0` | flash write ok / failed |

## 5. Commands (phone → detector), written to `2c86686a…`

| command | effect | source |
|---|---|---|
| `BTreqMUTE:1` / `BTreqMUTE:0` | mute / un-mute the current alert | `DashboardActivity` mute button |
| `BTreqMUTE:3` / `BTreqMUTE:4` | receive-mode on / off (toggle) | `DashboardActivity.setListeners$lambda$24` |
| `BTreqMMEM:1,<MHz>` / `BTreqMMEM:0,<MHz>` | add / delete **mute memory** for the current alert. The app builds the argument from the alert's `info` field by removing the dots and dropping the last digit; prior-art captures show it arriving on the wire as integer MHz. For MRCD the app adds 5000. Prior art says the R8 refuses it without a GPS fix | `setListeners$lambda$23` |
| `BTreqUMRK:1` | add a user mark at the current position | Dashboard |
| `BTreqUMRK:0` | delete the user mark here | Dashboard |
| `BTreqUMRK:0,<lat>,<lng>` | delete the user mark at the given coordinates | `MapsFragment:761` |
| `BTreqRLCD:0` | delete the red-light camera here | Dashboard |
| `BTreqSETC:<write_index>=<value>` | change a setting (see SETTINGS.md). Examples: `BTreqSETC:0=1` Expert mode, `BTreqSETC:1=<n>` City mode, `BTreqSETC:101=<n>` volume | settings UI |
| `BTreqGWAP:` | W models: ask which Wi-Fi AP is configured (→ `RDrptWIAP`) | `WifiSettingActivity` |
| `BTreqSWAP:<ssid>,<password>` | W models: set the Wi-Fi AP | `WifiSettingActivity:373` |
| `BTreqGURL:` | ask for the download URL | `Utils:155` |
| `BTdnSTWFU:<type>,<mode>,<url>` | W models: the detector downloads and flashes from `<url>` itself. type `F` firmware / `D` database; mode `N` normal / `R` recovery | `FirmwareUpdateActivity:1376` |

The app also contains the string `BTrepMUTE:0` (`rep`, not `req`). It's the fallback in the mute-memory toggle and in one branch of the mute toggle that never runs. The module's whitelist doesn't contain it, so the detector **drops it**.

The BLE module forwards only a fixed whitelist of commands to the main processor. Three commands on that list are never sent by the app: `BTreqSPDD`, `BTreqRNSD` and `BTreqFACT`. See [UNDOCUMENTED_COMMANDS.md](UNDOCUMENTED_COMMANDS.md).

## 6. Firmware / database update over BLE (non-Wi-Fi models)

The source is `helper/firmware_update/FirmWareUpdateWorker.java` (18 k lines, mostly decompiled as a state machine), so this section is a summary.

- The update file has a **240-byte header** that the app parses for: model number, merge version, and per-image `ver` / `offset` / `size` / `checksum` for UI, DSP, GPS, sound DB, GPS DB, BLE, interface 1/2/3 (keypad / laser IF). Images not present in the file are skipped.
- Framing commands on the command characteristic: `BTdnSTART`, then a `BTdn<XX>STR` … `BTdn<XX>END` pair per image, then `BTdnFLSWR` (start flash write) and `BTdnFINIS`. Image codes: `UI` UI, `DS` DSP, `GP` GPS, `SD` sound DB, `GD` GPS DB, `BT` BLE, `I1`/`I2`/`I3` interfaces. Each command waits for `RDrespACK`.
- Data is sent in **1024-byte blocks**. Each block is split into 240 + 240 + 240 + 240 + 64 bytes and written to `Data_1`…`Data_5` (service 4, which the updater finds by index 3). The app then sends `BTdnWRDON` and waits up to 4 s for an ACK.
- The module firmware has a matching state machine: `BTdnSTART`, then image markers / `BTdnWRDON`, then `BTdnFINIS`, then `BTdnFLSWR`. So the R8 hardware does support BLE update. Every published R8 project still updates over USB with Uniden's "R Series Tool".
- Flash progress comes back as `RDrptWSTS` and the result as `RDrptWEND:1/0`.
- I didn't decode the exact command order or the checksum algorithm. **Don't use this path without a confirmed recovery method.** A bad flash could brick the detector.

## 7. Open questions (need a live capture or a device)
- What `Data_2` / SETTINGS_2 (`5a87b4ef…`) carries.
- Units and format of `voltage`, `altitude`, `gpsStatus`, `warning`, `raw_value` and `rcv_mode_status`. PRIOR_ART.md covers what captures have shown.
- Arguments and replies for `BTreqSPDD`, `BTreqRNSD` and `BTreqFACT`. The main-MCU firmware that interprets them is encrypted.
