# DigiBox Simplified

A passive audio PCB for a uBITX running CAT-capable firmware. It keeps the complete audio section from **Minimal Through Hole v1.1** and uses a regular USB cable directly to the **Raduino for CAT and PTT**.

```text
Computer / USB hub ↔ USB sound card ↔ DigiBox Simplified ↔ Radio audio
Computer / USB hub ↔ Raduino USB                         ↔ CAT + PTT
```

No separate UART module, optocoupler, PTT transistors, battery, indicators or selector switch are needed. The PCB has no power input. The USB hub is optional if the computer has two free ports. The previous three designs remain separate and unchanged.

## Open the design

| File | Purpose |
|---|---|
| [KiCad project](digi_box_simplified.kicad_pro) | Open in KiCad 10 |
| [Native schematic](digi_box_simplified.kicad_sch) | Single-sheet A4 landscape, IEC symbols |
| [Native PCB](digi_box_simplified.kicad_pcb) | Routed, through-hole, two layers |
| [Schematic PDF](digi_box_simplified_schematic.pdf) | Readable circuit drawing |
| [PCB PDF](digi_box_simplified_pcb_layout.pdf) | Front and mirrored-back views |
| [Board BOM](bom.csv) | 27 component positions; external pots/modules/cables excluded |
| [Verification record](checks/verification.json) | Source/output hashes and native checks |

The board retains the existing **120 × 90 mm**, 1.6 mm FR-4 outline, mounting holes and audio placement. This revision reduces components; it does not yet reduce the board size. No new Gerber package or GitHub release is included at this stage.

## Audio retained

- Two **Bourns LM-NP-1001-B1L** isolation transformers.
- Required front-panel **10 kΩ linear TX/RX pots**; no onboard presets.
- Sound-card **left TX output only**; leave the right output disconnected.
- Matched RX range jumpers, optional microphone load, DC-blocking capacitors and RF filters.

There are **10 fixed resistors, 6 capacitors, 2 transformers, 6 cable headers and 3 setup headers**, plus four mounting holes. Audio values match Minimal v1.1. C1/C2/C103 remain **10 µF bipolar**; C101 remains **2.2 µF non-polar film**. The image's 1 µF capacitors and attenuation values were not substituted.

## Wiring

| Header | Pin order |
|---|---|
| J1 — TX pot, VH 3.96 mm | 1 LOW/GND_PC; 2 WIPER; 3 HIGH |
| J2 — RX pot, VH 3.96 mm | 1 LOW/GND_PC; 2 WIPER; 3 HIGH |
| J101 — sound-card output, XH 2.50 mm | 1 LEFT audio; 2 GND_PC |
| J102 — sound-card microphone input, XH 2.50 mm | 1 MIC; 2 GND_PC |
| **J104 — radio microphone, XH 2.50 mm** | **1 MIC; 2 GND_RADIO** |
| J105 — radio speaker pair, XH 2.50 mm | 1 SPK+; 2 SPK−; keep the pair floating at the PCB |

**J104 now has two pins.** Do not reuse the older three-pin MIC/PTT harness unchanged. The radio's PTT contact is left unconnected by this interface.

JP1/JP2 use matching shunts: 1–2 SENSITIVE, 3–4 NORMAL (default), 5–6 STRONG. JP4 is normally open; close it only if the sound card requires the 2.2 kΩ microphone load. Setup headers are 2.54 mm. TX/RX pot connections are required for the audio paths to work.

CAT USB runs directly from the computer/hub to the Raduino, bypassing this PCB. It can join computer and radio grounds externally, so the complete system is **not fully galvanically isolated**, despite the two audio transformers.

## WSJT-X setup

| Setting | Use |
|---|---|
| Rig | Yaesu FT-817 |
| Serial port | The Raduino's actual COM port or Linux serial-device name; not the literal `USB` selection |
| Baud | 38400 for the published stock v5.1 source; match the installed KD8CEC configuration |
| Data / stop bits / handshake | 8 / 1 / None as a starting configuration; match the installed firmware |
| PTT Method | CAT |
| Force DTR / RTS | Leave unforced |
| Mode / split | USB / None initially |
| Audio device | The separate USB sound card; use its connected left output |

The [stock uBITX v5.1 setup](https://github.com/afarhan/ubitx_v5/blob/master/ubitx_v5.1_code.ino) starts serial at 38400 baud. Its [CAT source](https://github.com/afarhan/ubitx_v5/blob/master/ubitx_cat.ino) implements frequency/mode control and PTT ON/OFF. [KD8CEC's CAT implementation](https://github.com/phdlee/ubitx/blob/master/ubitx_20/cat_libs.ino) also supports these commands through its FT-817-based protocol. This establishes source-code support, not a test on the user's radio or every stock firmware version.

Use **Test CAT**, then **Test PTT**, and confirm return to receive when released. The supplied screenshot uses Mode=None, which leaves USB/LSB selection to the operator; setting USB explicitly requests upper sideband. See the [WSJT-X radio settings guide](https://wsjt.sourceforge.io/wsjtx-doc/wsjtx-main-2.7.0.html#_radio). There is no independent hardware PTT fallback; losing USB is not a guaranteed command to stop an existing transmission.

## Checks and limits

Native KiCad 10.0.8 reports **0 ERC violations, 0 DRC violations, 0 unconnected items and 0 schematic-parity findings**. All **68 pad/net assignments** and **23 audio net partitions** match the retained audio circuit, with J104's return moved from old pin 3 to new pin 2. No check exclusions were added. The board has 76 signal track segments, no vias and four filled ground pours with the existing 3 mm copper separation.

The supplied reference image does not include transformers and explicitly labels its circuit untested. We used its direct CAT/PTT arrangement while retaining our existing audio circuit. Physical fit, CAT communication, audio levels and RF behaviour still need prototype testing. No fabrication order or physical qualification is implied.
