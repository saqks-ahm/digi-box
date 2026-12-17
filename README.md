# VU3HZW Digi Box

A DIY interface for connecting **WSJT-X** to a **uBITX or similar homebrew radio** for digital modes such as FT8.

It sends received audio to the computer, feeds transmit audio into the radio, and lets WSJT-X switch between receive and transmit automatically.

## How it connects

```text
Audio: Computer ↔ USB hub ↔ Sound card ↔ Digi Box ↔ Radio
PTT:   Computer → USB hub → UART       → Digi Box → Radio
CAT:   Computer ↔ USB hub ↔ Digi Box   ↔ Raduino USB (full v1.0)
```

The hub, sound card and UART are separate modules inside the enclosure. They connect to the main PCB using cables and headers.

## PCB variants

All variants provide transformer-isolated TX/RX audio and adjustable audio levels. Full and Minimal include hardware PTT; Simplified uses CAT for PTT.

| Feature | Full v1.0 — with CAT | Minimal Through Hole v1.1 | DigiBox Simplified |
|---|---|---|---|
| Radio control | CAT or hardware PTT | Hardware PTT only; tune manually | Direct Raduino USB CAT + PTT |
| Hardware PTT signal | DTR or RTS, jumper-selected | DTR only | None needed |
| TX sound-card output | Left and right mixed | Left only | Left only |
| TX/RX level controls | Onboard or front-panel | Front-panel only | Front-panel only |
| Selector | CAT / PTT / OFF | PTT enable / OFF | None |
| Indicators | Green power and red PTT | Red PTT only | None |

**Full v1.0** comes in mixed SMD/through-hole and all-through-hole layouts with the same circuit. **Minimal v1.1** removes the extra features and uses through-hole parts throughout.

## CAT and KD8CEC firmware

CAT means **computer control of the radio**: reading or changing frequency and mode, and commanding transmit/receive.

[KD8CEC firmware](https://github.com/phdlee/ubitx) runs on the uBITX Raduino and provides FT-817-compatible CAT commands. Our intended use is to let WSJT-X control frequency, mode and PTT through the Raduino's USB connection. The firmware runs in the radio; Digi Box carries the USB connection. See the [firmware's CAT implementation](https://github.com/phdlee/ubitx/blob/master/ubitx_20/cat_libs.ino).

On Full v1.0, CAT mode disables the separate DTR/RTS hardware PTT path. Minimal uses DTR hardware PTT and does not need CAT firmware.

The full board switches CAT **D+ only**; USB power and ground remain connected. Stop CAT transmission in software before selecting OFF. A connected CAT cable also joins computer and radio grounds.

## Core components

- **USB hub, sound card and FT232RL UART module:** computer audio and control connections.
- **Two Bourns LM-NP-1001-B1L transformers:** TX/RX audio isolation.
- **Two 10 kΩ linear pots:** TX drive and RX level adjustment.
- **4N35 optocoupler:** passes the hardware PTT command across the isolation barrier.
- **BC547B, BC557B and 2N2222A-family transistors:** drive the optocoupler and radio PTT input.
- **Protected single-cell 18650:** powers the radio-side PTT driver. USB 5 V powers the computer side; no onboard charger or booster.

**[DigiBox Simplified](hardware/simplified/README.md)** keeps Minimal’s audio circuit and uses CAT for PTT. It needs no separate UART module, optocoupler, driver transistors or battery. It is entirely through-hole.

The UART, optocoupler, PTT transistors and battery listed above apply to Full/Minimal; Simplified omits them.

## Files and downloads

| PCB | Build guide | Release |
|---|---|---|
| Full v1.0 mixed — 100 × 80 mm | [KiCad, schematic and wiring](hardware/README.md) | [Download](https://github.com/saqks-ahm/digi-box/releases/tag/v1.0-mixed) |
| Full v1.0 through-hole — 120 × 90 mm | [KiCad, schematic and wiring](hardware/through_hole/README.md) | [Download](https://github.com/saqks-ahm/digi-box/releases/tag/v1.0-through-hole) |
| Minimal v1.1 through-hole — 120 × 90 mm | [KiCad, schematic and BOM](hardware/minimal_through_hole/README.md) | [Download](https://github.com/saqks-ahm/digi-box/releases/tag/v1.1-minimal-through-hole) |
| DigiBox Simplified — 120 × 90 mm | [KiCad, schematic and BOM](hardware/simplified/README.md) | Not released |

Releases include Gerber/drill files, schematic and PCB PDFs, and a board BOM. Open the editable projects in **KiCad 10**; keep the shared library folders in place.

**Prototype status:** physical assembly and radio testing are still pending. See [remaining checks](06_OPEN_ISSUES_AND_VERIFICATION.md).

Designed by **VU3HZW**. Hardware/docs: [CERN-OHL-P-2.0](LICENSE). Scripts: [MIT](LICENSES/MIT.txt). [Third-party notices](THIRD_PARTY.md) · [Contributing](CONTRIBUTING.md).
