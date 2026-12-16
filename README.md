# VU3HZW Digi Box

**A DIY USB audio and push-to-talk interface for amateur-radio digital modes.**

Digi Box connects a computer running software such as **WSJT-X** to a uBITX or a similar homebrew transceiver. It carries received audio to the computer, sends the computer's transmit audio to the radio, and lets the software operate the radio's push-to-talk input.

The design uses separate USB sound-card, USB-to-UART and USB-hub modules. The Digi Box PCB connects those modules to the radio through audio isolation transformers, adjustable audio levels and an optocoupler-based PTT circuit. The USB modules are external to the main PCB and connect with cables and headers. The hub lets the sound card and UART share one USB cable to the computer.

**Designed by VU3HZW.** Three KiCad PCB variants are included. The latest is **Minimal Through Hole v1.1**.

> **Prototype status:** the saved designs pass the retained KiCad electrical and PCB checks. Actual parts, module startup, radio compatibility, enclosure fit and on-air performance still need physical prototype testing. Downloads are engineering prereleases, not a claim of universal compatibility or manufacturing qualification.

## How it works

Think of Digi Box as a translator between your computer's sound and control signals and your radio's audio and PTT connections.

```mermaid
flowchart LR
    PC[Computer / WSJT-X] <-->|USB| HUB[USB hub]
    HUB <-->|USB| AUDIO[USB sound card]
    HUB -->|USB| UART[USB-to-UART module]
    AUDIO -->|Transmit audio| TX[TX level control and isolation transformer]
    TX -->|Microphone input| RADIO[Transceiver]
    RADIO -->|Speaker or headphone audio| RX[RX input range, isolation transformer and level control]
    RX -->|Microphone input| AUDIO
    UART -->|"DTR (RTS optional on v1.0)"| PTT[Optocoupler and PTT transistor]
    PTT -->|PTT input| RADIO
```

### Receive: radio → computer

The radio's speaker or headphone output enters the RX audio circuit. An input-range setting and a 10 kΩ RX control let you set a useful audio level. A Bourns **LM-NP-1001-B1L** isolation transformer passes the audio to the USB sound card, which sends it to WSJT-X for decoding.

Digi Box does not add automatic gain control or a digital noise-removal system. The level controls help you match the radio and sound card without deliberately discarding weak signals.

### Transmit audio: computer → radio

WSJT-X generates the digital-mode audio. The USB sound card sends it through the TX level control and a second isolation transformer to the radio's microphone input. You adjust the TX control to suit the radio.

The full v1.0 designs combine the sound card's left and right outputs through separate components. Minimal v1.1 uses the **left output only**; the right output stays unconnected.

### Push-to-talk: software → radio

When WSJT-X asserts the selected UART control output, the PCB's transistor circuit lights the LED inside a **4N35 optocoupler**. Light carries the command across the electrical separation. On the radio side, a **2N2222A-family transistor** pulls the radio's PTT input low to request transmit. Releasing the command releases hardware PTT.

The circuit uses normal **active-LOW DTR/RTS signals**; it does not require FTDI signal inversion. Full v1.0 lets you select DTR or RTS with a jumper. Minimal v1.1 uses DTR only. The red indicator shows the enabled hardware PTT command, not confirmed RF output from the radio.

### Power and isolation

The UART module's USB +5 V powers the PC-side circuitry. A separate, protected **single-cell 18650 battery** powers the radio-side PTT driver. There is no onboard battery charger or voltage booster.

Two audio transformers and the optocoupler separate the audio/PTT paths electrically. In the full v1.0 design, a connected **direct CAT USB cable joins the PC and radio grounds**, so the complete box must not be described as fully galvanically isolated. Minimal v1.1 has no CAT path.

## Choose a PCB

| Feature | Full v1.0 — mixed assembly | Full v1.0 — through-hole | Minimal v1.1 — through-hole |
|---|---|---|---|
| Board size | 100 × 80 mm | 120 × 90 mm | 120 × 90 mm |
| Assembly | 26 SMD passives; remaining parts through-hole | All components through-hole | All components through-hole |
| Audio isolation | Two transformers | Two transformers | Two transformers |
| TX audio input | Left/right mixing | Left/right mixing | Left channel only |
| TX/RX level controls | Onboard presets **or** front-panel pots | Onboard presets **or** front-panel pots | Front-panel pots required |
| Hardware PTT input | DTR or RTS, jumper-selected | DTR or RTS, jumper-selected | DTR only |
| CAT USB path | Included | Included | Omitted |
| Panel switch | CAT / PTT / OFF | CAT / PTT / OFF | PTT enable / OFF |
| Indicators | Green power, red hardware PTT | Green power, red hardware PTT | Red hardware PTT only |
| Board component positions | 55 | 55 | 47 |
| Detailed guide | [Mixed-board guide](hardware/README.md) | [Through-hole guide](hardware/through_hole/README.md) | [Minimal guide](hardware/minimal_through_hole/README.md) |

**CAT** means computer control of radio settings, such as frequency and operating mode, through the radio’s own USB connection. It is an optional separate path on the full boards.

The two full v1.0 boards have the same electrical circuit. Minimal v1.1 is a reduced circuit with different connector pin schedules. Its smaller component count does not change the current 120 × 90 mm board outline.

## Downloads and releases

Each PCB has its own release tag so its manufacturing files are easy to identify:

| PCB | GitHub release | Open in KiCad | Schematic |
|---|---|---|---|
| Full v1.0, mixed assembly | [v1.0-mixed](https://github.com/saqks-ahm/digi-box/releases/tag/v1.0-mixed) | [digi_box.kicad_pro](hardware/digi_box.kicad_pro) | [PDF](hardware/digi_box_schematic.pdf) |
| Full v1.0, through-hole | [v1.0-through-hole](https://github.com/saqks-ahm/digi-box/releases/tag/v1.0-through-hole) | [digi_box_tht.kicad_pro](hardware/through_hole/digi_box_tht.kicad_pro) | [PDF](hardware/through_hole/digi_box_tht_schematic.pdf) |
| Minimal v1.1, through-hole | [v1.1-minimal-through-hole](https://github.com/saqks-ahm/digi-box/releases/tag/v1.1-minimal-through-hole) | [digi_box_minimal_tht.kicad_pro](hardware/minimal_through_hole/digi_box_minimal_tht.kicad_pro) | [PDF](hardware/minimal_through_hole/digi_box_minimal_tht_schematic.pdf) |

A release contains its **Gerber/drill ZIP, schematic PDF, front/back PCB PDF, PCB component BOM, release manifest and SHA-256 checksums**. GitHub's **Source code (zip)** download contains the editable projects and their shared libraries. Keep that source directory structure intact.

You can also find the reviewed Gerber ZIPs beside each native project in this repository. Use the ZIP for the exact variant you intend to build. The schematic is the authority for connections; the PCB is the authority for placement and copper. PDFs are exported views.

[Release packaging and publishing guide](.github/RELEASING.md).

## What you need to build a box

Alongside the selected PCB and its BOM components, the complete interface needs:

- A USB hub, USB sound card and USB-to-UART module exposing the chosen PTT signal. FT232RL is the current UART reference.
- Appropriate 10 kΩ linear TX/RX controls, panel switch and indicators for your chosen variant.
- A protected 1S 18650 battery, matching battery pigtail and suitable external charging arrangement.
- Mating connector cables, radio audio/PTT cables, panel sockets and an enclosure.

The USB hub, sound card, UART, battery and panel hardware are not mounted as modules on the main PCB. The released PCB BOM is a **board component list**, not a complete enclosure shopping list. Match transistor pinouts, component dimensions and connector polarity to the selected footprints before assembly.

TX/RX panel pot connections are **J1/J2**, using three-pin **VH 3.96 mm** connectors. Most other cable headers use **XH 2.50 mm** connectors; setup jumpers use **2.54 mm** headers. Check each variant's own pin schedule rather than relying on wire colours or a module's header order.

## Getting started

1. Choose a variant using the table above and read its detailed guide.
2. Download that release's **Source code (zip)**, or clone the repository:

   ```bash
   git clone https://github.com/saqks-ahm/digi-box.git
   cd digi-box
   ```

3. Open the selected `.kicad_pro` in **KiCad 10**. The retained native checks and exports were produced with **KiCad 10.0.8**. Install KiCad's standard symbols, footprints and 3D libraries.
4. Keep `hardware/DigiBox.pretty`, `hardware/DigiBox.kicad_sym` and `hardware/DigiBox.3dshapes` in their existing locations. Minimal v1.1 also has its own `DigiBoxMinimal.kicad_sym`.
5. Inspect the schematic, PCB, component list and radio/module wiring before assembly.
6. Configure WSJT-X to use the USB sound card and the UART's DTR or RTS PTT output, as supported by your variant. Check that the chosen UART actually exposes that output.

For full v1.0, use **either** each onboard preset **or** its corresponding panel pot; fitting both together changes the circuit. Minimal v1.1 requires both panel pots.

The full v1.0 CAT selector opens **D+ only**. CAT +5 V, D− and ground remain connected. Stop CAT transmission in software before selecting OFF: opening the USB data path does not cancel a command the radio has already accepted. The minimal version's enable/OFF switch disables its hardware PTT path.

## Design status

The retained checks report **zero ERC violations, PCB DRC violations, unconnected items and schematic-parity findings** for all three projects, under the recorded rule settings. The designs include separate PC/radio copper areas and reviewed manufacturing exports.

These checks do not demonstrate actual USB enumeration, UART startup behaviour, weak-signal decoding, RF immunity or every radio's PTT load. Some UARTs can assert a control output while a serial port opens or resets. These behaviours remain prototype verification work. See the [open engineering items](06_OPEN_ISSUES_AND_VERIFICATION.md) and each variant's guide for the applicable limits.

## Project map

| Location | Contents |
|---|---|
| `hardware/` | Original mixed-board KiCad project, drawings and shared libraries |
| `hardware/through_hole/` | Full through-hole v1.0 project and exports |
| `hardware/minimal_through_hole/` | Minimal through-hole v1.1 project, BOM and exports |
| `hardware/checks/` | Retained engineering checks and simulation evidence |
| `hardware/datasheets/` | Manufacturer and supplier reference documents |
| `hardware/tools/` | Export, packaging and validation utilities |
| `design_evidence/connections/` | Independent full-v1.0 connection specification |
| Root numbered documents | Detailed full-v1.0 design records; use the minimal guide for v1.1 differences |
| `.github/` | Release notes, release workflow and publishing instructions |

The root `BOM.xlsx` and `CPL.xlsx` are specifically for **LionCircuits assembly of the 26 SMD parts on the original mixed board**. They are not assembly files for either through-hole board.

## Contributing

Reports about assembly, sourcing, measured performance and radio/module compatibility are welcome. Include the PCB variant, radio, UART/sound-card modules and a clear description of what you observed. For design changes, explain the reason and include relevant schematic/PCB checks.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow. Run the portable repository check with:

```bash
python3 hardware/tools/check_project.py
```

## Licence and credits

Project-authored hardware designs and accompanying documentation are available under **[CERN-OHL-P-2.0](LICENSE)**. Project-authored Python utilities and release automation use the **[MIT licence](LICENSES/MIT.txt)**, except files carrying an explicit different licence. The shared pot-header preview and its generator retain **CC0-1.0**.

KiCad library content, manufacturer documents, supplied assembly templates and uBITX firmware excerpts retain their respective licences and notices. See [THIRD_PARTY.md](THIRD_PARTY.md) for attribution and scope. This project is not affiliated with or endorsed by those manufacturers, KiCad, WSJT-X or CERN.
