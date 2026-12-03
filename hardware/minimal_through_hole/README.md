# Minimal Through Hole v1.1 — VU3HZW Digi Interface

J1/J2 use the shared project-local [pot-header 3D preview](../DigiBox.3dshapes/README.md). Keep that model directory with the projects; reload the board and 3D viewer after this model-path update.

This is the separate minimal circuit requested on 3 December 2026. It is based on the all-through-hole v1.0 project, with no CAT interface, no left/right TX mixer, no onboard level presets, DTR-only hardware PTT and no green power indicator. The red hardware-PTT indicator and a simple PTT enable/OFF switch remain. Both v1.0 projects and the original mixed-board LionCircuits spreadsheets remain separate and unchanged.

| Open / use | File |
|---|---|
| KiCad project | [digi_box_minimal_tht.kicad_pro](digi_box_minimal_tht.kicad_pro) |
| Native PCB-only schematic | [digi_box_minimal_tht.kicad_sch](digi_box_minimal_tht.kicad_sch) |
| Native routed PCB | [digi_box_minimal_tht.kicad_pcb](digi_box_minimal_tht.kicad_pcb) |
| Single-sheet schematic PDF | [digi_box_minimal_tht_schematic.pdf](digi_box_minimal_tht_schematic.pdf) |
| Front / mirrored-back PCB PDF | [digi_box_minimal_tht_pcb_layout.pdf](digi_box_minimal_tht_pcb_layout.pdf) |
| Main-PCB BOM | [bom.csv](bom.csv) |
| Gerber and drill package | [digi_box_v1.1_minimal_through_hole_gerbers.zip](digi_box_v1.1_minimal_through_hole_gerbers.zip) |
| Source, checks and output bindings | [checks/verification.json](checks/verification.json) |

## What changed

| v1.0 feature | v1.1 change |
|---|---|
| CAT USB routing and mode selection | J110/J111 and their wiring are removed. J107 now connects only a PTT enable/OFF contact. |
| Stereo TX inputs and mixing | Keep the sound card's **left** output through C101/R1. Remove C102/R2. The right output stays unconnected. |
| Onboard or panel level controls | Remove RV1/RV2. Two external **10 kΩ linear front-panel pots are required**, connected through J1/J2. |
| DTR/RTS selection | Remove JP3 and the RTS connection. J103 now has +5 V, GND and normal active-LOW DTR only. |
| Green power LED | Remove R113 and the green LED connection. J106 is now a two-pin red-LED connector. |

The eight removed board references are **C102, R2, RV1, RV2, JP3, R113, J110 and J111**. J101/J103/J106/J107 use smaller headers with the new pin schedules below. J1/J2 retain their larger VH connectors.

The main board has **47 functional positions**, **20 fixed resistors**, **8 capacitors**, two transformers, three transistors and one optocoupler. Four mounting holes are additional. All components use through-hole footprints; there are no SMD pads or routing vias. The BOM records board positions, including J112's wire-entry site; it is not a complete box purchasing order.

Both audio isolation transformers, the three 10 µF bipolar capacitors, RX sensitivity ranges, optional microphone load, RF filters and complete existing optocoupler/transistor PTT driver are retained. The discussed capacitor substitutes were not adopted. C101 remains the selected 2.2 µF non-polar film reference; C1/C2/C103 remain 10 µF 50 V bipolar.

## Connections

| Port | Connector | Pin order |
|---|---|---|
| J1 — TX panel pot | VH, 3-pin, 3.96 mm | 1 LOW/GND_PC; 2 WIPER; 3 HIGH |
| J2 — RX panel pot | VH, 3-pin, 3.96 mm | 1 LOW/GND_PC; 2 WIPER; 3 HIGH |
| J101 — TX sound-card input | XH, 2-pin, 2.50 mm | 1 LEFT audio; 2 GND_PC |
| J102 — sound-card microphone input | XH, 2-pin, 2.50 mm | 1 MIC; 2 GND_PC |
| J103 — USB/UART | XH, 3-pin, 2.50 mm | 1 USB +5 V; 2 GND_PC; 3 DTR# |
| J104 — radio MIC/PTT | XH, 3-pin, 2.50 mm | 1 MIC; 2 active-LOW PTT output; 3 GND_RADIO |
| J105 — radio speaker pair | XH, 2-pin, 2.50 mm | 1 SPK+; 2 SPK−; keep the pair floating at the PCB |
| J106 — red panel LED | XH, 2-pin, 2.50 mm | 1 cathode/GND_PC; 2 anode through R114, 10 kΩ |
| J107 — PTT enable/OFF | XH, 2-pin, 2.50 mm | Close 1–2 to enable; open to disable the optocoupler LED and red indicator |
| J112 — battery pigtail | Soldered wire-entry pads | 1 BAT+; 2 BAT−/GND_RADIO; **do not fit the XH header** |

Use mating female-contact plugs on the wiring. **Do not reuse the old J101/J103/J106/J107 harnesses without adapting them to these pin orders.** The 10 kΩ potentiometers are off-board and do not appear as RV1/RV2 on this PCB. Identify the actual pot's LOW/wiper/HIGH terminals before making its cable. With either panel pot disconnected, its audio path is incomplete; there is no onboard preset or bypass.

JP1 and JP2 retain one matching 2.54 mm shunt each: 1–2 SENSITIVE, 3–4 NORMAL (default), 5–6 STRONG. Match both ranges. The range acts before the RX transformer; the front RX pot acts after it. JP4 remains normally open; close it only if the selected sound card requires its 2.2 kΩ microphone load.

## Operation and power

The external USB hub still connects the PC to the sound card and UART modules. No USB receptacle or module is mounted on this PCB, and this version has no CAT connection. Connect only the chosen sound-card LEFT output and its return to J101; never short left and right outputs together. Select the connected output channel in WSJT-X and choose DTR for hardware PTT.

The normal active-LOW DTR driver is retained: BC547B Q3 drives BC557B Q1, which supplies the 4N35 LED. No FT_PROG inversion is required by this circuit. The independent protected 1S 18650 powers the radio-side 4N35/P2N2222AG base drive, with no booster, charger or USB power connection to the radio-side rail. Match the specified transistor pinouts before substitution.

J107 is a two-wire **enable/OFF contact**, not a UART selection or CAT switch. It may use the existing panel switch's suitable contact pair after continuity checking. When enabled, asserted LOW DTR commands PTT; released HIGH DTR releases it. Opening J107 disables this hardware keying path. The red LED follows the enabled hardware command, not actual radio RF output. A real UART can assert DTR while opening/resetting a port; actual startup behaviour still needs testing.

Solder the selected matching SM-2P battery pigtail into J112's existing 1.0 mm holes. Verify mating polarity and provide enclosure strain relief. Use the protected 1S arrangement and compatible external charging; no charging circuitry was added.

## PCB, assembly and validation

The board retains the through-hole option's **120 × 90 mm** outline and mounting centres: (5,5), (115,5), (5,85), (115,85) mm from the top-left corner. It is two-layer FR-4, nominal 1.6 mm, requested green solder mask and white silkscreen. The marking includes **Designed by VU3HZW v1.1**. Component placement retains the established through-hole reference envelopes and mechanical pattern; this revision does not claim a smaller enclosure footprint.

Twenty fixed resistors use horizontal DIN0207 axial reference footprints: 0.25 W, 1%, 7.62 mm lead spacing. C3/C4 and C110/C111 retain 5 mm lead-spacing ceramic footprints, with their C0G/NP0 and X7R ratings respectively. The remaining film and bipolar capacitors keep the selected through-hole packages. Actual purchased dimensions, mating plugs and enclosure fit remain to check.

Native KiCad 10.0.8 reports **0 ERC violations, 0 PCB DRC violations, 0 unconnected items and 0 schematic-parity findings**. The 117 component pad/net entries match native schematic XML; all 39 resulting net partitions match the planned reduction from v1.0. The layout has 193 track segments, zero routing vias, four filled ground pours, the existing full-height 3 mm domain barrier and four mounting keepouts. Signal tracks are 0.30 mm; power/ground tracks are 0.50 mm. No check exclusions were added.

Both PDFs are A4 landscape; the PCB PDF contains front and mirrored-back views. The Gerber ZIP is unmirrored and uses a common absolute origin. It contains seven Gerber layers, separate plated/non-plated drills and the native job file. There are no stencil/paste layers for this all-through-hole board. Use this v1.1 package, not either v1.0 ZIP or the root mixed-board BOM.xlsx/CPL.xlsx.

These checks establish native and export consistency, not physical prototype qualification. No whole-radio/USB/software simulation, new manufacturer-corner PTT validation, real module startup test or RF/audio measurement is claimed. The prior driver values and connections are retained; actual parts, UART behaviour, audio levels, battery, cables and enclosure still require the applicable [physical checks](../../06_OPEN_ISSUES_AND_VERIFICATION.md). No fabrication order or release was made.

Keep this directory inside `hardware/`: it shares the parent `DigiBox.pretty` footprints and has its own local `DigiBoxMinimal.kicad_sym` for the reduced connectors. Edit this native project and regenerate its own exports after changes. The older mixed-board tools and LionCircuits export target v1.0; do not run them against this project without explicitly adapting their scope.
