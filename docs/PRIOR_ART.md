# Prior art: Uniden R4 / R8 / R8w / R9 BLE protocol

Read-only review of 7 public GitHub repos (shallow clones), done 2026-12-18. Nothing was built, run or installed from them, and instructions found inside them were ignored. Every claim below is attributed to the repo that makes it, with `file:line` references relative to that repo's root. Where a repo prints coordinates from the author's location, this file shows `<LATHEX>` / `<LONHEX>` instead.

## Contents

- Repo summary
- Per-repo findings
  - 1. vortexopenclaw_radar-detector-protocols
  - 2. JeremyWhittaker_unidenr8_bluetooth
  - 3. AegisX86_UnidenR8wlink
  - 4. Smoke3785_smk-uniden-bluetooth
  - 5. sullystuff_uniden-r8w-bluetooth-connector
  - 6. Nygman212_Radar-Auto
  - 7. suburbazine_OpenRadar
- Cross-repo comparison
  - Agreements
  - Contradictions
  - Gaps nobody covers
- Authority ranking
- Practical takeaways for our R8 work

---

## Repo summary

| Repo | Language | License | Last commit | Primary evidence | Hardware tested |
|---|---|---|---|---|---|
| [vortexopenclaw/radar-detector-protocols](https://github.com/vortexopenclaw/radar-detector-protocols) (`uniden/`) | docs + YAML | MIT for code, CC BY 4.0 for docs | 3a7034b0, 2026-12-17 ("0.11.11") | HCI snoops of the official app, iPhone app logs, third-party display logs, own detectors. Claims tagged Verified / Inferred / Documented. | R4 (UI 143), R4W, R8 (UI 145), R8W (UI 144, with jammers), R9W |
| [JeremyWhittaker/unidenr8_bluetooth](https://github.com/JeremyWhittaker/unidenr8_bluetooth) | Python | MIT | 46c7e1af, 2026-09-09 | Bench and road captures from his own R8, graded OFFICIAL / OBSERVED / UPSTREAM / UPSTREAM-UNVERIFIED / INFERENCE | R8 (non-W) fw 1.43, Pi Zero 2 W, BlueZ 5.82 |
| [AegisX86/UnidenR8wlink](https://github.com/AegisX86/UnidenR8wlink) | Python (bleak) | MIT | 9072bc2f, 2026-08-01 | JADX decompile of R/Tach (`com.uniden.rtach`) plus btmon and nRF captures | One R8w, UI 127, date 20251002, Pi 4, BlueZ 5.82 |
| [Smoke3785/smk-uniden-bluetooth](https://github.com/Smoke3785/smk-uniden-bluetooth) | Go (tinygo bluetooth) | none | 73afef7a, 2026-09-08 | Not stated. Marked WIP. | R4 (author's own). R9 untested. |
| [sullystuff/uniden-r8w-bluetooth-connector](https://github.com/sullystuff/uniden-r8w-bluetooth-connector) | ESP32-C3 NimBLE + Flutter | none found | c2bced59, 2026-08-13 | A "recovered R/TACH 1.0.9" app. States: "Real-R8W wire behavior is hardware-unverified". | none claimed |
| [Nygman212/Radar-Auto](https://github.com/Nygman212/Radar-Auto) | Android / Kotlin | GPL-3.0 | 5db84928, 2026-12-18 | Code comments say "HCI-verified" and "bench-verified". No captures or evidence docs. | R4 / R8 / R8W / R9W per comments and release notes |
| [suburbazine/OpenRadar](https://github.com/suburbazine/OpenRadar) | Android / Kotlin | Apache-2.0 | 4ff3fd31, 2026-12-18 | Calls itself "clean-room". Its examples are copied from AegisX86. The settings table cites `R.json`, apparently an app asset. | none claimed |

---

## Per-repo findings

### 1. vortexopenclaw_radar-detector-protocols (`uniden/`)

**Evidence.** PROTOCOL.md:7-11, :141; README.md:122-130; CAPTURING.md.
- Sources are HCI snoops of the official app, iPhone app logs, logs from a third-party display, and a "Dukes DevTrace".
- There is no decompile.
- Each claim is tagged Verified, Inferred or Documented.

**Advertising.** PROTOCOL.md:21-89.
- The name is `<model>@xx`, where xx is the last byte of the address.
- The address is random static, `E0:00:00:00:..`.
- Manufacturer data is 1 byte: `00` normally, `01` in pairing mode (seen on the R8).

**Pairing.** PROTOCOL.md:78-89.
- Just Works, with no PIN.
- Pairing fails with SMP error `0x09` unless the detector is in pairing mode.
- Before bonding, the custom characteristics return "Insufficient Encryption".
- Device Information can be read before bonding.

**GATT.** PROTOCOL.md:91-120; opcodes.yaml:23-43.
- Same 7 custom UUIDs as everyone else.
- Settings 2 is read only.
- POI is read + notify.
- Response has properties `0x12` (read + notify). Subscribe to it before sending commands.
- 0x2A24 is "WBM0..." (module ID).

**Device Information strings.** PROTOCOL.md:735-789.
- R4/R8 0x2A28: `R8/145/113/126/107/20261110/116/124/113`.
- R8W 0x2A28: `R8W/144/113/127/107/20261110/116/124/126/999/999/999`.
- Field meanings: UI, DSP, GPS, SoundDB, GPSDB, Keypad, Laser I/F, BT/WiFi.
- Fields 6 and 7 vary between `999`, `000` and `124`.
- There is also a `REV/0/0/999/...` variant.

**Framing.** PROTOCOL.md:122-127.
- UTF-8 with no terminator.
- Hex values are uppercase.

**Commands.** PROTOCOL.md:137-298; opcodes.yaml:45-68.

| Command | Reply on R4/R8 | Reply on R8W | Notes |
|---|---|---|---|
| `BTreqMUTE:1` / `:0` / `:4` / `:3` | `RDrptMUTE:x=1` | `BTdnGDEND` | About 2 s of alert pause follows. `RDrespNAK` if already muted. |
| `BTreqMMEM:1,<fMHz>` / `BTreqMMEM:0,<fMHz>` | R8 refuses without a GPS fix: `RDrptMMEM:1=0,24201` | | Accepted once there is a fix. |
| `BTreqSETC:<n>=<v>` | `RDrespACK`, then a Settings 1 notify, then `RDrptSETC:1` | `RDrespACK`, then a Settings 1 notify, then `BTdnSDSTR:1` | 329 writes made on an R8. |
| `BTreqGURL:` / `BTreqGWAP:` | No reply, or NAK | `RDrptDURL:https://www.unidenup.com/R4W/R4W_latest.bin` (R8W/R4W) | |
| `BTreqUMRK` | | | "Inferred, not tried". |

**Alerts.** PROTOCOL.md:302-503.

| Field | Meaning |
|---|---|
| 1 | `00` radar, `01` laser not jamming, `02` jamming |
| 6 | Direction. Can be `0` (no direction) on the R4 and for laser. |
| 8 | Jammer state: `0` armed, `-1` receive only |

- Laser strength is fixed: 8 on the R8, 5 on the R4.
- R8 laser example: `1,01,LASER,8,0,1,0,1&0&0&0`.
- Gun numbers 1, 2 and 16 are verified.
- Mute codes 3 and 6 are verified on the R9W. Codes 4 and 5 are inferred (5 is probably K Block).
- On the R8W, slot order is laser, Ka, K.
- The R9W has 8 slots.
- GT3/GT4 band names are inferred.

**Telemetry.** PROTOCOL.md:505-541.

| Field | R9W | R8W | R4W | R8 | R4 |
|---|---|---|---|---|---|
| 5 | C | C | C | N | N |
| 6 | D | N | D | N (D only when Dim is Auto) | D |

- Field 4 ranges 0-108 and resets after a SETC.
- Some early R8 sessions sent no telemetry notifies, so it recommends polling.

**Settings 1.** PROTOCOL.md:543-578, :856-1284; opcodes.yaml:118-212.
- 240 bytes.
- For 0-140, the byte offset equals the setting index.
- K filter records sit at bytes 141-188, 6 bytes each: mode, direction, min MHz (BE16), max MHz (BE16).
- Indices 173-181 are stored at byte index + 16.
- Ka block settings are at bytes 228 and 234.
- Full name map, for example: 1 City Mode, 2/3/4 X/K/Ka sensitivity, 7 GPS, 20-27 laser jammer, 53 background colour, 68 speed unit, 79 Rear K Mute, 101 volume, 102 dim.
- Claims the R4, R8 and R8W use identical indices.

**POI.** PROTOCOL.md:97, :1293-1298.
- Records: `01 0B` (13 bytes), `02 0A` (12 bytes), `03 08` (10 bytes).
- Byte 1 is the remaining length. Tagged Inferred.
- A parked R4 or R8 notifies `00 00` about once a second.

**Firmware/database update.** None over BLE.
- W models only fetch an OTA URL (`GURL`) and update over Wi-Fi.
- The R4 and R8 don't answer GURL.

**Internal slips.**
- PROTOCOL.md:466 calls 15005991 "Response".
- OPEN-QUESTIONS.md:209 says "field 8" for mute changes.
- The POI `00 00` notify is called Inferred at :1297 but Verified at :97.
- It says SPEEDCAM has "no captured example".

### 2. JeremyWhittaker_unidenr8_bluetooth

**Evidence.** EVIDENCE.md:7-15; PROTOCOL.md:31-41.
- Every claim carries a grade: OFFICIAL / OBSERVED / UPSTREAM / UPSTREAM-UNVERIFIED / INFERENCE.
- It builds on AegisX86 (cited as UPSTREAM).
- EVIDENCE.md is the current document. PROTOCOL.md is stale and contradicts it in places, listed below.

**Official facts.** EVIDENCE.md:24-68.
- The R8 has no Wi-Fi.
- R/Tach support arrived in firmware 1.41 (2026-02-03).
- Firmware 1.35 made Bluetooth on by default.
- Firmware updates go over USB using the "Uniden R Series Tool" with a CP210x driver.
- Firmware 1.43 shipped GPS database 260702.

**Advertising and GATT on the R8.** EVIDENCE §6, lines 200-317.
- Advertises as `R8@xxxx` from a random static address, with no service UUIDs in the advertisement.
- 5 services.
- Vendor UUIDs are identical to the R8w's.
- 0x2A24 = `BTM10`; 0x2A29 = `ATTOWAVE`.
- 0x2A26 = `NA/NA/NA/NA/NA/NA/NA/NA`.
- 0x2A28 = `R8/143/113/126/107/20260702/999/999/113`.
- 0x2901 user descriptions (§16.1): Data_1 = S1, Data_2 = S2, Data_3 = POI, Data_4 = Alerts, Data_5 = Telemetry, plus Command and Response.
- All 5 data characteristics allow write-without-response.

**Pairing.**
- The first pair succeeded with a KeyboardDisplay agent that answers confirmation prompts.
- pairing.py:351-369 says the detector "has already shown the same code on its own screen", which suggests numeric comparison rather than Just Works.

**Telemetry.** §7, §10-12, §20.
- Exactly 7 fields, about every 1.0 s.
- On the R8, fields 5 and 6 read `N` / `N`.
- Field 4 is a small integer. Field 3 (warning) is 0.
- GPS status letters (§12.1): C = fix, D = no fix, E = unknown first packet.
- Speed is mph, confirmed by regression against GNSS: slope 1.0003, offset +0.85 mph (§20.3).
- Altitude is feet MSL (§20.4).
- All 8 compass points verified (§20.5).
- There is no latitude or longitude anywhere in telemetry. A 40-encoding search with a positive control found nothing (§18).

**SPEEDCAM.** §21, EVIDENCE.md:1983-2082.
- 365 packets of `SPEEDCAM,<dist>,45`.
- Distance is in feet, derived from speed.
- 45 is the speed limit.

**Alerts.** §19, EVIDENCE.md:1654-1825.
- 252 packets from one real Ka encounter, e.g. `1,00,KA,1,25,35.4700,F,1&0&0&0`.
- Strength 1-8; raw value 25-138; direction walked F/S/R.
- Mute stayed 1 and the id stayed `00`.
- Frequency jittered by 0.030 GHz.
- All-clear is `0&0&0&0` (7 bytes, 4 slots).

**POI.** §13, §16-17; EVIDENCE.md:964-1243, 1435-1569.
- Record lengths 13/12/10, verified at blob sizes 23, 36, 73 and 83.
- All three types observed. Byte 1 was never interpreted.
- A user mark made with the MARK button matched the vehicle position to within 8 m and 3.8 m.
- The characteristic returns a nearby subset that moves with the vehicle: cameras first, then marks, nearest first.
- It notifies at 1 Hz with the whole window. An empty window is 2 bytes.

**Settings.**
- S1 is 240 bytes and has structure.
- S2 is 240 bytes of `ff`.

**Commands.** §14-15, EVIDENCE.md:1247-1392.
- `BTreqUMRK:1` works. This is the first time it was shown on hardware.
- Reply: `RDrespACK`, then `RDrptUMRK:1=1`.
- Targeted delete: `BTreqUMRK:0,<LATHEX>,<LONHEX>` returns `RDrptUMRK:0=1,<LAT>,<LON>`.
- The hex must be uppercase. Lowercase was mis-parsed and returned status 3.
- The Response characteristic is silent unless a command is sent (§16.3).
- CAPABILITIES.md:158-166 lists `BTreqSETC:<i>=<v>` as untested.

**Firmware update.**
- Only the USB tool's `UMR` command is mentioned (CAPABILITIES.md:138).
- Nothing over BLE.

**Internal staleness.**
- PROTOCOL.md:22-24 and §4 say no active alert has been seen. EVIDENCE §19 has one.
- PROTOCOL.md:775-779 lists POI lengths 15/14/12. EVIDENCE §13.1 settles on 13/12/10.
- PROTOCOL.md §8 says there is "no write path". EVIDENCE §14-15 reports writes made from standalone scripts.

### 3. AegisX86_UnidenR8wlink

**Evidence.** README.md:305-353; PROTOCOL.md:4-6.
- JADX decompile of R/Tach plus btmon and nRF captures from one R8w.
- "Confirmed" means seen on hardware.

**Device Information.** PROTOCOL.md:35-37.
- 0x2A26 = `R8W/NA/NA/NA/NA/20251002/NA/NA`.
- 0x2A28 = `R8W/127/109/122/103/20251002/999/999/120`.

**Advertising.** PROTOCOL.md:43-64.
- Random static address `E0:00:00:00:23:D4`.
- Advertises only in pairing mode (MENU → BT Pairing → MENU) or when paired and idle.
- Stops advertising once anything connects.

**Pairing.** PROTOCOL.md:66-98.
- Pairing is mandatory.
- Unpaired, BlueZ's subscribe to 0x2a05 gets "Insufficient Authentication", then "Repeated attempts".
- The first attempt often fails with AuthenticationFailed; a retry works.
- The agent must stay alive during pairing.

**MTU.** PROTOCOL.md:100-113.
- Packets up to about 55 bytes, so the MTU must be raised.

**GATT.** PROTOCOL.md:119-137; client.py:32-40.
- Data service: `18424398-7cbc-11e9-8f9e-2a86e4085a59`.
- Command service: `1842467c-7cbc-11e9-8f9e-2a86e4085a59`.

| Characteristic | UUID | Properties |
|---|---|---|
| Telemetry | `6c290d2e-1c03-aca1-ab48-a9b908bae79e` | R / WwoR / N |
| Alerts | `6eb675ab-8bd1-1b9a-7444-621e52ec6823` | R / WwoR / N |
| POI | `15005991-b131-3396-014c-664c9867b917` | R / WwoR / N |
| Settings1 | `2d86686a-53dc-25b3-0c4a-f0e10c8dee20` | R / WwoR / N |
| Settings2 | `5a87b4ef-3bfa-76a8-e642-92933c31434f` | R / WwoR / N |
| Command | `2c86686a-53dc-25b3-0c4a-f0e10c8dee20` | WwoR |
| Response | `5987b4ef-3bfa-76a8-e642-92933c31434f` | R / N |

- Claims POI and the settings characteristics never notify (PROTOCOL.md:160-174).

**Telemetry.** PROTOCOL.md:177-235; protocol.py:132-168.
- Format: `voltage&poi&gps&warning&scanCount&wifiStatus&brightnessStatus`.
- The GPS group is `dir,speed(mph),alt(ft),status`.
- Example: `12.1&0&W,0,193,C&0&12&D&D`.
- Fields 5 and 6 read D/D (B once).
- The POI group `SPEEDCAM,500,35` is synthetic and its unit is unconfirmed.
- "scanCount is not a count."
- Notifies every 1-2 s.

**Alerts.** PROTOCOL.md:239-358; protocol.py:222-261.
- 9 fields: flag, alert_id (always 00), band, strength 1-8, raw_signal, frequency in GHz or laser gun ID, direction F/S/R, mute 1-6, rcv_mode (always 0).
- Decompiled field names include `raw_value` / `info`.
- Band strings: K, Ka (sent as `KA` on the wire), X, LASER, MRCD, MRCT, RT3, RT4, K POP, Ka POP. Only K and KA were seen.
- Mute codes: 1 not muted and 2 muted are confirmed. 3 mute memory, 4 auto mute memory, 5 blocked, 6 quiet ride are not.
- Laser gun table 0-19, from `getBandFrequency`, untested.
- Example: `1,00,KA,3,33,33.7850,R,1&0&0&0`.

**POI.** PROTOCOL.md:362-401; protocol.py:280-311.
- Type 01 = 13 bytes, 02 = 12, 03 = 10.
- Layout: type, unknown byte, lat f32 BE, lon f32 BE, angle u16 BE, speed u8.
- An empty database reads `0000`.
- Layout untested.

**Settings.** PROTOCOL.md:405-435.
- S1 is about 200 bytes. A guess at K lockout slots: `01 02 5e82 5e8c`.
- S2 is all `ff`.
- 0x2901 descriptors were not read.

**Commands.** PROTOCOL.md:439-465; client.py:51-57, :371.
- ASCII strings taken from `Constant.java`, all untested: `BTreqMUTE:1/0`, `BTreqMMEM:1/0` (no argument), `BTreqUMRK:1/0`, `BTreqRLCD:0`.

**Firmware update.**
- Not covered.
- An `isI9` flag suggests the parser is shared with other models.

### 4. Smoke3785_smk-uniden-bluetooth

**Evidence.** readme.md:1-7.
- WIP. The author has an R4. The R9 is untested.
- There are no evidence documents and nothing is labelled verified.
- The repo ships a prebuilt arm64 binary in `dist/`. It was not run.

**UUIDs.** types/types.go:88-100.
- Alerts, Settings (2d86686a), Status (6c290d2e), Response and Command.
- Mislabels 0x180A as "GenericAttribute".

**Behaviour.** uniden/uniden.go.
- Subscribes to every characteristic.
- Reads Settings on connect (:440-474).
- SyncTime writes the timezone setting (:409-432).
- Its "Mute" is `BTreqSETC` setting volume to 0, not `BTreqMUTE` (:358-407).
- The generic setter is `BTreqSETC:<idx>=<v>` (:343-355).

**Telemetry and alerts.**
- Status field 4 is labelled "Signal" (:562-581).
- Alert comment: `1,00,K,5,123,24.1090,0,1` (:599-600). This is 8 fields, with direction `0` on the R4.
- parseGPS treats D as Disconnected and C as Connected, and never parses speed (misc.go:64-80).

**Per-model settings indices.** uniden/settingsDefs.go.
- R8 indices match vortex for most settings, including 1, 2-4, 5, 8-11, 15-17, 28, 31, 32, 37, 48-51, 53, 59-62, 64, 66-76, 78, 80, 83, 85, 87, 89-91, 100-102.
- Its R4 table differs systematically from vortex: speed unit 60, background 50, volume 91, priority 46, and others.
- main.go:39-67 sends `BTreqSETC:50=0..7` to an R4 as background colour. Vortex and OpenRadar say index 50 is Auto Mute Memory.
- R9 indices are shifted again.
- Copy-paste bugs (:753-771):
  - Ka band colour on the R8 is 53, which duplicates Background.
  - All-threat display is 65, which duplicates Scan icon.
  - Auto dim mode is 80, which duplicates Dark mode.

**Firmware update.** None.

### 5. sullystuff_uniden-r8w-bluetooth-connector

**Evidence.** README.md:7-8, :367-380.
- The grammar comes from a "recovered R/TACH 1.0.9" app. The `docs/protocol.md` that described it now exists only in git history.
- States: "Real-R8W wire behavior is hardware-unverified".
- The app enumerates R4, R8, R9 and AE903i names.
- The R3 is listed as a user-supplied, unverified requirement.

**UUIDs.** r8w_monitor.cpp:205-217.
- Same UUIDs, but POI is named "Settings3".

**Commands.** r8w_monitor.cpp:210-212.
- Exact UTF-8, no terminator, write-without-response.
- Replies are `RDrespACK` or `RDrespNAK:<code>`.

**Security.** r8w_monitor.cpp:3051-3052.
- NoInputNoOutput, bonding on, MITM off, Secure Connections on. That is Just Works.

**Connect sequence.** r8w_monitor.cpp:2085-2250.
1. Connect.
2. Secure the link (bond required).
3. Set MTU 512.
4. Discover services.
5. Subscribe to Alerts and Status (required).
6. Subscribe to S1, S2, POI and Response (optional).
7. Read Alerts and Status.
8. Read 0x2A26 and 0x2A28.

- The model is taken from the Software Revision prefix (contract.hpp:293-306).

**Alerts.** r8w_monitor.cpp:1182-1243.
- Fields: detected_flag, alert_id, alert_type, rssi (1-8), raw_value, info, direction, mute_type (1-6), rcv_mode_status (optional).
- Only the R8 reports direction (contract.hpp:363-371).

**Writes.** README.md:50-56; r8w_monitor.cpp:1961-1986.
- On R4 and R8 it writes `BTreqSETC:101=0` (volume 0) on connect.
- It doesn't know the dimmer index.

**Other.**
- The `escort_protocol/` directory is about Escort detectors and isn't relevant.
- No firmware update.

### 6. Nygman212_Radar-Auto

Android Auto radar app. The Uniden code is in `app/src/main/java/com/example/uniden/`, with UnidenPacketParser.kt (2138 lines) and UnidenAdapter.kt (920 lines).

**Evidence.**
- Comments assert "HCI-verified" (UnidenPacketParser.kt:53-58) and "bench-verified R4/R8/R9W laser protocol" (README.md:18).
- No captures or evidence documents back these up.
- The release notes read like they were written with an AI assistant (Build numbers, Phase labels). Treat its "verified" as unverified.

**UUIDs.** UnidenPacketParser.kt:35-46.
- The standard set, with these comments:
  - Command `2C86686A` is "write-without-response 0x04".
  - Response `5987B4EF` is "notify 0x12".
  - `15005991` is "GPS & POI status" (UnidenAdapter.kt:645).
- A test uses a made-up short form, `5987b4ef-0000-1000-8000-00805f9b34fb` (Step1115VerificationTest.kt:329).

**Commands.** UnidenPacketParser.kt:58-66, :380-410.
- `BTreqMUTE:1/0/4`. MUTE:4 is "Laser Jammer Disarm (Receive-Only)".
- `BTreqMMEM:1,<fMHz>` and `BTreqMMEM:0,<fMHz>`.
- MRCD gets a +5000 MHz offset (`R8W_MRCD_MMEM_OFFSET_MHZ`, :66). For example, MRCD 24.150 is sent as `29150`.
- Mute memory is refused for Ka, Laser and POP.
- `BTreqSETC:1=<v>`, where 0 = Highway and 1 = City.
- UserMark writes are suppressed on the R8w "to avoid `RDrespNAK`" (:495). The fallback it would send is a legacy binary frame, not UMRK.

**Responses.** UnidenPacketParser.kt:1521-1575.
- R4/R8 prefixes: `RDrptMUTE`, `RDrptMMEM`, `RDrptSETC`.
- W-model prefixes: `BTdnGDEND`, `BTdnSDEND`.
- Jammer reports (UnidenAdapter.kt:273): `4=1` means receive-only; `3=1` means re-armed.

**Alerts.** :803-900, :1160-1175.
- Field 7 mute codes 1-6, with the same meanings as AegisX86 (:894).
- For laser:
  - Field 8 `-1` means RECEIVE_ONLY.
  - Field 1 `2` means JAMMING.
  - Field 1 `1` with field 8 `0` means armed.
  - This matches vortex.
- Laser gun IDs 1 = LTI 20/20 and 2 = Stalker are "bench-verified" (:827).

**POI.** :1958-2013.
- `01 0B`: lat, lon, u16 heading, u8 speed limit. A speed camera.
- `02 0A`: lat, lon, heading. A red-light camera.
- `03 08`: lat, lon. A user mark.
- `00 00` terminates.
- This agrees with vortex that byte 1 is a length, and is the only repo that assigns meanings to the types.

**Firmware update.** None.

### 7. suburbazine_OpenRadar

A comma.ai / Android Auto radar app. The Uniden code is in `android/core-radar/src/main/kotlin/com/openradar/core/radar/`.

**Evidence.**
- "Clean-room" (UnidenProtocolParser.kt:41).
- Its example strings are copied from AegisX86: `1,00,KA,3,33,33.7850,R,1`, `SPEEDCAM,500,35`, `&D&D`.
- The settings schema comes from `R.json` (UnidenHardwareSettings.kt:229), which looks like an R/Tach asset.
- No hardware claims.

**GATT.** UnidenProtocolParser.kt:6-23.
- Standard UUIDs.
- UnidenBleDriver.kt:291 requests MTU 512.
- UnidenBleDriver.kt:189-192 writes commands without response.
- UnidenBleDriver.kt:208 prefers already-bonded devices because the R8/R8w "only advertises when unpaired or disconnected".

**Alerts.** UnidenProtocolParser.kt:73-121.
- Needs at least 8 fields.
- Laser gun table 0-19 (:46-66). It matches AegisX86's decompiled table: 0 Generic, 1 LTI 20/20, 2 Stalker, ... 15 DragonEye Compact, 16 DragonEye, 17 PoliScan, 18 Traffistar s350, 19 Vitronic Poliscan.
- Mute codes 1-6 (:220).

**Telemetry.** :130-163.
- POI group is `kind,distanceFeet,speedLimitMph`. That agrees with Whittaker's road data.
- GPS group is `compass,speedMph,alt,status`.

**Commands.** :188-199.
- `BTreqMUTE:1/0`.
- `BTreqMMEM:1/0` with no frequency, which is the AegisX86 form.
- `BTreqUMRK:1/0`.
- `BTreqSETC:<w>=<v>`.

**Settings.** UnidenHardwareSettings.kt.
- The most explicit write-index vs read-offset model in any repo.
- A setting's byte offset is the running sum of the sizes of all settings before it.
- These write indices are 2-byte big-endian (:229-233): 143-144, 147-148, ... 171-172, and 202-203, 206-207, 210-211, 214-215.
- K Block slots: 8 groups of 4 write indices from 141 (mode, direction, min, max). User slots 1-5 are at 153 + 4(n-1) (:172-175). The batch helper writes min, max, direction, then mode (:579-597).
- This reproduces vortex's "index + 16 from 173 on" independently: 8 two-byte pairs add 16 bytes.
- Names: 0 Menu Mode, 1 City/Highway, 39-47 Ka segments 1-9 with frequency ranges, 48 Alert Priority, 49 Mute Memory Bands, 50 Auto-Mute Memory, 87 Quiet Ride speed, 90 Limit speed, 91 GMT, 92 DST, 97-99 delete-all MM / AMM / user marks, 100 Memory Quota, 101 Master Volume, 102 Dim Level, 109 Speed Camera Quiet Ride, 180 Auto-Mute Alert Level, 181 Alert Temp Vol.
- Dark mode writes 102 = 1 or 5 (UnidenBleDriver.kt:114).

**Firmware update.** None.

---

## Cross-repo comparison

### Agreements

These hold across every repo that addresses the point.

- **Services and characteristics.** Data service `18424398-…`, command service `1842467c-…`, plus 0x180A. The 7 custom characteristic UUIDs are identical on R4, R8, R8w and R9W. Commands go to `2c86686a` with write-without-response. Replies come back on `5987b4ef` as notifications.
- **Encoding.**
  - Text is UTF-8 / ASCII with no terminator.
  - Alert slots are separated by `&`; fields within a slot by `,`.
  - Requests are `BTreqXXXX:...`. Replies are `RDrespACK` / `RDrespNAK`, then `RDrpt…` (R4/R8) or `BTdn…` (W models).
- **Alerts.**
  - 4 slots (8 on the R9W). All-clear is `0&0&0&0`.
  - Field order: flag, id/jam, band, bars 1-8, raw, freq-GHz-or-gun, direction, mute code.
  - Band string `KA` on the wire.
- **Telemetry.**
  - 7 `&` fields: voltage, POI warning, GPS `dir,speed,alt,status`, then 4 more.
  - Speed in mph, altitude in feet.
  - No latitude or longitude.
- **POI.**
  - Records of 13/12/10 bytes for types 01/02/03, with big-endian float32 lat/lon.
  - An empty or parked read is `00 00`.
- **Settings 1.**
  - 240 bytes. Written with `BTreqSETC:<index>=<value>`.
  - For R8/R8W, the core indices agree across vortex, Smoke and OpenRadar: 1 mode, 2-4 sensitivity, 50 auto-mute memory, 68 speed unit, 91 GMT, 100 memory quota, 101 volume, 102 dim.
- **Connection.**
  - Bonding is required for the custom characteristics.
  - The detector advertises only in pairing mode, or when bonded and not connected.
  - A large MTU is needed because packets exceed 20 bytes.
- **Firmware.** No repo shows a firmware or database update over BLE.

### Contradictions

| # | Topic | Claim A | Claim B | Assessment |
|---|---|---|---|---|
| 1 | R8W telemetry fields 5/6 | Aegis: `D`/`D` (once `B`) at UI 127 | Vortex: field 5 `C`, field 6 `N` on R8W at UI 144 | Probably firmware-dependent, or tied to settings. Vortex says field 6 tracks Dim=Auto. R8 reads `N`/`N` in both Whittaker and vortex. |
| 2 | Alert field 1 | Aegis: `alert_id`, always `00` | Vortex and Radar-Auto: laser jam state, `01`/`02` | Not a real conflict. Aegis only saw radar. Vortex's reading is better supported. |
| 3 | Alert field 8 (9th field) | Aegis and sullystuff: `rcv_mode`, always 0 | Vortex and Radar-Auto: jammer state, `0` armed / `-1` receive only | Same as #2. The decompiled name `rcv_mode` is consistent with "receive-only mode". |
| 4 | MMEM argument | Aegis and OpenRadar: `BTreqMMEM:1` with no argument (from `Constant.java`) | Vortex: `BTreqMMEM:1,<fMHz>`, captured. Radar-Auto: adds +5000 for MRCD. | Vortex's form is the one captured on the wire. The no-argument form is a decompile prefix. |
| 5 | UMRK | Vortex: "Inferred, not tried". Radar-Auto: suppressed, fears NAK. | Whittaker: `BTreqUMRK:1` works on an R8, plus `BTreqUMRK:0,<LATHEX>,<LONHEX>` with uppercase hex | Whittaker has hardware evidence. Bare `BTreqUMRK:0` is still untested. |
| 6 | SPEEDCAM telemetry | Vortex: "no captured example". Aegis: synthetic example, unit unconfirmed. | Whittaker: 365 real packets, distance in feet, limit 45 | Whittaker wins. |
| 7 | POI notify | Aegis: POI never notifies | Whittaker: notifies at 1 Hz with the whole window. Vortex: `00 00` at about 1 Hz when parked. | Aegis probably tested with an empty database. Whittaker's catalogue code also sets `notifies=False` by choice, which adds confusion. |
| 8 | Settings 2 properties | Aegis and Whittaker: R / WwoR / N | Vortex: read only | Unresolved. It may differ by model or firmware. Nobody uses S2 anyway: all `ff`. |
| 9 | Pairing method | Vortex and sullystuff: Just Works (NoInputNoOutput works) | Whittaker: a KeyboardDisplay agent got a confirmation prompt, and the detector "showed the same code" | Probably the R8 offers numeric comparison when the host advertises display capability, and falls back to Just Works with NoIO. Not tested both ways by anyone. |
| 10 | 0x2A24 model number | Whittaker, R8 fw 1.43: `BTM10` | Vortex: `WBM0…` | Different BT modules or firmware. Not reliable for model ID. Use the 0x2A28 prefix. |
| 11 | R8 0x2A28 tail fields | Whittaker: `…/20260702/999/999/113` | Vortex: `…/20261110/116/124/113`, or `999`/`000` | Fields 6-7 (Keypad, Laser I/F per vortex) vary by unit, possibly with an attached jammer. |
| 12 | POI byte 1 | Aegis and Whittaker: unknown | Vortex (inferred) and Radar-Auto: remaining length | The arithmetic fits: 0x0B + 2 = 13, 0x0A + 2 = 12, 0x08 + 2 = 10. Very likely a length byte. |
| 13 | POI record lengths in Whittaker | PROTOCOL.md:775-779: 15/14/12 | EVIDENCE §13.1: 13/12/10 | PROTOCOL.md is stale. 13/12/10 is correct. |
| 14 | R4 SETC indices | Smoke: R4 has its own map (speed unit 60, background 50, volume 91…) | Vortex: R4/R8/R8W share indices. sullystuff writes 101 (volume) to the R4. OpenRadar has one table with R4 option subsets. | Three sources against one. Smoke's R4 table is suspect, unless it reflects older R4 firmware. |
| 15 | How to mute | Smoke: SETC volume = 0 | Everyone else: `BTreqMUTE:1` | Both work, but they do different things. Volume 0 is persistent; MUTE is per-alert. |
| 16 | NAK form | Vortex: bare `RDrespNAK` | sullystuff: `RDrespNAK:<code>` | Unresolved. Parse both. |
| 17 | R8 telemetry notify | Vortex: some early R8 sessions sent no notifies | Whittaker: steady 1 Hz | Possibly the firmware before 1.41/1.43, or a CCCD that wasn't enabled. Polling as a fallback is cheap. |
| 18 | Mute code 5 | Aegis, OpenRadar, Radar-Auto: "blocked mute" | Vortex: likely K Block (inferred) | Probably the same thing: a K Block filter is a "blocked" mute. |
| 19 | Telemetry field 4 | Aegis: "not a count" (12-56 seen) | Vortex: 0-108, resets after SETC. Smoke: "Signal". | Meaning unknown. |
| 20 | Gatso band names | Aegis and OpenRadar: `RT3` / `RT4` | Vortex: `GT3` / `GT4` (inferred) | Neither was captured. |
| 21 | R/Tach-supported R8 firmware | Whittaker (OFFICIAL): BT app support from fw 1.41 | Vortex's R8 is at UI 145 | Consistent: 145 is newer. |

### Gaps nobody covers

- **Firmware or database update over BLE.** Nobody shows it, and the evidence says it doesn't exist.
  - The R8 updates over USB with the "Uniden R Series Tool" over CP210x serial (Whittaker).
  - W models download an OTA binary over Wi-Fi from a URL that the detector reports over BLE (`BTreqGURL:`, vortex).
  - The USB protocol (Whittaker mentions a `UMR` command) is undocumented.
- **Settings 2.** Its meaning is unknown, and it was all `ff` on every unit read.
- **Settings 1 gaps.**
  - Bytes 182-227 are mostly unnamed. OpenRadar has 202-215 as 2-byte pairs but gives no labels.
  - Write indices above about 110 are known only from OpenRadar's `R.json` table and vortex's map. None are verified against hardware.
- **Band strings never captured:** X, K POP, Ka POP, MRCT, Gatso (RT/GT), and laser on the R8W.
- **Mute codes 4 and 5** were never captured on an R8.
- **Commands never tried on hardware:** `BTreqRLCD:0`, `BTreqMUTE:3` on non-W models, bare `BTreqUMRK:0`.
- **Telemetry fields 3-6.** Only the letter values are known. Their meanings are guesses.
- **POI type 02 vs 03.** Which is a red-light camera and which a user mark rests only on Radar-Auto's say-so, though Whittaker's MARK test produced records whose type can be checked.
- **Lockouts.** It's unknown whether mute-memory or lockout entries created with the R8's front-panel buttons can be read back over BLE.
- **Security details.** Nobody checked whether the link uses LE Secure Connections or legacy pairing, the key size, or whether bonds survive power cycles or detector factory reset.
- **R9 (non-W).** No data.
- **0x2901 descriptor names.** Only Whittaker read them, on one R8.

---

## Authority ranking

1. **vortexopenclaw_radar-detector-protocols.** The broadest and most current (2026-12-17).
   - Covers five models, using HCI snoops of the official app.
   - Has explicit Verified / Inferred tags.
   - The only full Settings 1 map.
   - The only captured MMEM / SETC / GURL reply sequences.
   - Correctly separates R4/R8 (`RDrpt`) from W models (`BTdn`).
   - Weaknesses: a few internal slips (POI `00 00` tagged both Verified and Inferred, SPEEDCAM "no example", 15005991 called "Response"); UMRK left untried.
2. **JeremyWhittaker_unidenr8_bluetooth.** The deepest hardware validation on our exact model, the non-W R8 on fw 1.43.
   - Ground-truths units against GNSS.
   - Characterises POI behaviour.
   - Has real Ka and SPEEDCAM captures.
   - The only proof that UMRK works.
   - Grades every claim.
   - Use EVIDENCE.md, not PROTOCOL.md, which is stale.
3. **AegisX86_UnidenR8wlink.** The original decompile source; most other repos derive from it.
   - Useful for names, enumerations and the laser gun table.
   - Its "Confirmed" set is small (one R8w, early firmware).
   - Several decompile-only claims were later corrected: the MMEM argument, field 1/8 meaning, POI notify.
4. **suburbazine_OpenRadar.** Worth reading only for its Settings 1 write-index / read-offset model and named table from `R.json`. That table independently agrees with vortex's +16 offset. It has no hardware evidence.
5. **Nygman212_Radar-Auto.** Agrees with vortex on the laser/jammer fields, MMEM with frequency, and POI as type + length. It adds the MRCD +5000 MHz MMEM offset and the POI type meanings. Both of those additions are unverified, as are its "verified" claims, which have no artifacts behind them.
6. **sullystuff** and **Smoke3785.** Derivative and explicitly unverified. Smoke's R4 index table and duplicate indices are unreliable. sullystuff's connect sequence and NimBLE security settings are a useful working recipe for an ESP32.

---

## Practical takeaways for our R8 work

- **Model identification.** Use 0x2A28 (`R8/…`), not 0x2A24.
- **Bonding.** Bond first, with the detector in pairing mode (MENU → BT Pairing). Then raise the MTU (512 requested; about 55 bytes needed). Then enable CCCDs on Alerts, Telemetry, POI, Settings 1 and Response, subscribing to Response before writing commands.
- **Command writes.** Write-without-response, no terminator, uppercase hex.
- **Command replies.** Expect `RDrespACK`, then `RDrpt…` on Response. Accept both a bare `RDrespNAK` and `RDrespNAK:<code>`.
- **Mute memory.** Use `BTreqMMEM:1,<MHz>`. It needs a GPS fix.
- **User marks.** Use `BTreqUMRK:1`, which is proven on an R8.
- **Settings.** Use `BTreqSETC:<idx>=<v>`, cross-checked against vortex's map. The confirmation is a Settings 1 notify followed by `RDrptSETC:1`.
- **Telemetry.** Poll as a fallback in case it stops notifying.
- **Firmware updates.** Out of scope for BLE. Reverse-engineering that would mean the USB R Series Tool / CP210x path.
