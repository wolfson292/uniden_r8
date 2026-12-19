# Undocumented BLE commands: Uniden R8 (non-W)

The official app is only one source of commands. The firmware of the R8's BLE module (Attowave BTM10, Dialog DA145xx, `BLES` section of the update file) holds the complete command set, so I disassembled it. It is identical in R8 firmware v141.111.125 and v145.113.126. Offsets below are into that `BLES` image; load address `0x07FC0000`.

> **Status: all static analysis. None of these commands has been sent to a real R8 yet.** The main-processor firmware that actually runs `BTreq*` commands is encrypted, so argument formats for the new commands are inferred from naming and from their documented siblings.

## How the module routes phone writes

A write to the Command characteristic (`2c86686a…`) goes to a classifier at `0x6288`. It compares the first **9 bytes** of the value against fixed strings and returns a class:

| class | strings matched (exact 9-byte prefix) | handler |
|---|---|---|
| 1 | `BTreqSETC` `BTreqMMEM` `BTreqUMRK` `BTreqMUTE` `BTreqRLCD` **`BTreqSPDD` `BTreqRNSD` `BTreqFACT`** | `0x64d4`: forwards the value to the main MCU over UART, as a 10-byte header plus the arguments after it |
| 2 | `BTdnSTART` | start of a firmware/DB download |
| 3 | `BTdnUISTR/UIEND`, `DSSTR/DSEND`, `GPSTR/GPEND`, `SDSTR/SDEND`, `GDSTR/GDEND`, `I1..I3 STR/END`, `BTSTR/BTEND`, `BTdnWRDON` | image section markers and the 1024-byte block commit |
| 4 | `BTdnFINIS` | end of download |
| 5 | `BTdnFLSWR` | start the flash write |
| 0 | anything else | **not forwarded** |

Class 1 has a precondition. The module's link state (`*(0x07FCE074+0x18)`) must be `1`, the normal app link, and the byte at `+0x1A` must be `0`. Otherwise `BTreq*` falls through to the `BTdn*` checks. When the link is in its other mode (state `2`, set at `0x6db0`, which looks like update or factory mode), only the download commands are accepted.

Consequences:
- **There are no hidden debug or backdoor commands on the BLE side.** Anything outside the whitelist is dropped by the module and never reaches the main processor.
- The app's stray `BTrepMUTE:0` typo is dropped.
- The arguments after the 9-byte name aren't validated by the module; the main MCU parses them.

## Commands the app never sends (R8)

| command | likely meaning | evidence | likely syntax | risk |
|---|---|---|---|---|
| **`BTreqSPDD`** | **delete the speed camera** at the current location | The main MCU answers with `RDrptSPDD`, which the app calls `REPORT_SPD_DELETE` (`helper/BluetoothUtils.java`). Its sibling `BTreqRLCD:0` deletes a red-light camera. | `BTreqSPDD:0` by analogy with `BTreqRLCD:0` | low: changes the local DB only |
| **`BTreqRNSD`** | **delete a combined red-light + speed camera** here | The reply `RDrptRNSD` = `REPORT_RLC_SPD_DELETE` | `BTreqRNSD:0` | low |
| **`BTreqFACT`** | **factory reset** | The name, plus the module whitelist. The app does factory reset through the documented setting `BTreqSETC:96=1` instead. That setting is "Factory Reset?", a one-shot action with the single value `Yes`, sent as `=1` (`RadarItemSettingAdapter.bind$lambda$10$lambda$7`) | unknown, maybe bare or `:1` | **high: wipes settings, lockouts, user marks and the Bluetooth bond.** Prefer `BTreqSETC:96=1` |

The app shows the spot-delete commands for red-light cameras only (`BTreqRLCD:0`). Speed-camera and combined deletes are implemented end to end in the detector, with the module whitelist and the `RDrpt*` replies both in place. The app simply never exposes them.

## Documented by the app, rarely used elsewhere

| command | notes |
|---|---|
| `BTreqMUTE:3` / `BTreqMUTE:4` | Receive-mode on / off. This differs from `:1`/`:0` (mute/unmute) and is reported in alert field 8 (`rcv_mode_status`). |
| `BTreqUMRK:0,<LATHEX>,<LONHEX>` | Delete the user mark at the given coordinates, as uppercase float32 hex (Whittaker verified this on an R8). |
| `BTreqSETC:96=1` | Factory reset through settings. This is a one-shot action; the app sends `=1` for every single-value "Yes" item. |
| `BTreqSETC:97=1` / `98=1` / `99=1` | Delete all mute memories / all auto-mute memories / all user marks. These are one-shot actions; see [SETTINGS.md](SETTINGS.md). |
| `BTreqSETC:95=0/1` | Power-on self-test off/on. This is a normal Off/On setting, not a "run test now" command. |

## Module ⇄ main-MCU UART protocol (not reachable from the phone)

These strings live in the module but go over the internal UART, not GATT. They explain where everything on GATT comes from. The meanings are inferred from names and from the dispatcher at `0x6c04`, which maps each string to an internal class number.

| string | direction | inferred meaning |
|---|---|---|
| `RDreqSETS` | MCU → module | here is the settings blob; publish it on `Data_1` |
| `RDreqPOIS` | MCU → module | POI list → `Data_3` |
| `RDreqALTS` | MCU → module | alert frame → `Data_4` |
| `RDreqETCS` | MCU → module | telemetry frame → `Data_5` |
| `RDrptSETC/MMEM/UMRK/MUTE/RLCD/SPDD/RNSD/NMSG`, `RDrespACK/NAK` | MCU → module | command results, relayed to the phone on `Response` |
| `RDreqBTON` / `RDreqBTOF` | MCU → module | Bluetooth radio on / off (the menu setting) |
| `RDreqREPR` | MCU → module | **re-pair**: forget the bond and enter pairing mode (the module has a `Repair Mode` string) |
| `RDreqPMOD` | MCU → module | pairing/power mode change |
| `RDreqVERS` / `RDreqGVER` | MCU → module | ask for the module version; the answer is `BTrptMVER` |
| `RDreqCLER` | MCU → module | clear (bonds or buffers) |
| `BTrptPAIR` / `BTrptLINK` / `BTrptSLEP` | module → MCU | paired / link up / module sleeping, which drives the BT icon on the display |
| `BTrptMVER` | module → MCU | module firmware version |
| `BTrespACK` / `BTrespNAK` | module → MCU | ack of MCU requests |
| `ATTO-BLE-JIG` | — | the name the module looks for from its factory test jig |

## R8W only (for reference; you have an R8)

The R8W's ESP32-C3 module (`BLES` in `R8W_v144.113.127`) adds these:
- `BTreqGWAP:` / `BTreqSWAP:<ssid>,<pw>`: get and set the Wi-Fi AP. The app uses both.
- **`BTreqSURL`**: set the update URL. The app only ever *reads* it (`BTreqGURL:`). The main images are encrypted, so pointing it elsewhere is unlikely to accept foreign firmware. It is not tested.
- `BTdnSTWFU:<F|D>,<N|R>,<url>`: update over Wi-Fi. `BTdnWFDFA` / `BTdnWFDPR` are its Wi-Fi download fail / progress.
- Extra image markers: `BTdnALSTR/ALEND` (laser/ALP), `BTdnBKSTR/BKEND`, `BTdnBLSTR/BLEND`.
- On the UART side: `RDreqSURL`, `RDreqGWAP`, `RDreqDWAP`, `RDreqUPWF`, `RDreqFLSD`, `RDreqFLSW`, `RDreqREVS`, `RDreqSLEP`.
- Reports: `RDrptWIAP`, `RDrptDURL`, `RDrptDSTS`, `RDrptDEND`, `BTrptWFAI`, `BTrptFVER`.

## Suggested safe test order on an R8

1. `BTreqSPDD:0` and `BTreqRNSD:0`, parked next to a known speed camera. Watch `Response` for `RDrptSPDD` / `RDrptRNSD` and the payload format.
2. Try a malformed argument, e.g. `BTreqSPDD:9`, to learn the NAK format.
3. Leave `BTreqFACT` alone unless you're prepared to re-pair and re-enter settings. Back up first by reading `Data_1`, which has every setting.
