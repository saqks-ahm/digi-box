# Digi Box v1.0 — all-through-hole option

J1/J2 use the shared project-local [pot-header 3D preview](../DigiBox.3dshapes/README.md). Keep that model directory with the projects; reload the board and 3D viewer after this model-path update.

This is a separate assembly/layout option for the same v1.0 circuit. The original mixed SMD/through-hole project and its manufacturing ZIP remain unchanged. Neither option has been selected for the final order.

| Open / use | File |
|---|---|
| KiCad project | [digi_box_tht.kicad_pro](digi_box_tht.kicad_pro) |
| Editable schematic | [digi_box_tht.kicad_sch](digi_box_tht.kicad_sch) |
| Editable routed PCB | [digi_box_tht.kicad_pcb](digi_box_tht.kicad_pcb) |
| Schematic PDF | [digi_box_tht_schematic.pdf](digi_box_tht_schematic.pdf) |
| Front/back PCB PDF | [digi_box_tht_pcb_layout.pdf](digi_box_tht_pcb_layout.pdf) |
| Gerber/drill ZIP | [digi_box_v1.0_through_hole_gerbers.zip](digi_box_v1.0_through_hole_gerbers.zip) |
| All 31 resistors/capacitors | [passives.csv](passives.csv) |
| Verification and source/output hashes | [verification.json](checks/verification.json) |

## What changes

The board is **120 × 90 mm**, two-layer FR-4, nominal 1.6 mm, green mask and white silkscreen. The larger size gives flat axial resistors and leaded capacitors room for hand soldering. Mounting-hole centres are (5,5), (115,5), (5,85) and (115,85) mm from the board's top-left corner. This differs from the original 100 × 80 mm board and its mounting pattern.

All **55 functional positions use through-hole footprints**; the four mechanical mounts are additional. All 22 fixed resistors use horizontal DIN0207 reference packages: 0.25 W, 1%, 6.3 × 2.5 mm body and 7.62 mm lead spacing. C3/C4/C110/C111 use non-polar leaded ceramic reference packages with 5 mm lead spacing, maximum 5 × 2.5 mm body. Preserve C3/C4's 1 nF C0G/NP0 rating and C110/C111's 100 nF X7R rating. The other five capacitors retain their existing through-hole film/bipolar packages. Match actual purchased parts to these envelopes.

All component values and 47 functional nets match the original; the 149 component terminal/net entries match the native schematic XML. Ports, panel controls, DTR/RTS selection, PTT logic, audio isolation and separate radio battery are electrically unchanged. The layout has 197 track segments, one routing via, four filled ground pours and a full-height 3 mm domain barrier. CAT data retains its existing front-layer routing without vias. The marking includes **Designed by VU3HZW v1.0** and **ALL THROUGH HOLE**.

## Assembly

Fit either the onboard TX/RX presets or their corresponding panel pots, never both for one channel. Retain the setup jumpers and their original settings; [the pin/function list](../../18_COMPLETE_PCB_CONNECTION_LIST.md) applies to both layouts.

For the selected battery arrangement, **omit the J112 XH header** and solder a matching SM-2P pigtail into its 1.0 mm holes: pin 1 battery positive, pin 2 battery negative. Secure the lead to the enclosure for strain relief and verify the battery connector polarity. The XH footprint identifies the existing two-hole pattern; it does not require fitting an XH header for this assembly.

## Checks and exports

Windows KiCad 10.0.8 reports **0 ERC violations, 0 PCB DRC violations, 0 unconnected items and 0 schematic-parity findings**. The original five ignored DRC categories are unchanged; no exclusions were added. No SMD footprints or undrilled component pads remain. All 154 exported holes match native geometry at the drill file's precision, including four non-plated mounting holes and the routing via. The Gerber analyzer reports no findings.

Both PDFs remain A4 landscape; the PCB PDF has front and mirrored-back pages. The manufacturing ZIP contains seven Gerber layers, separate plated/non-plated Excellon drills and a native job file. Gerbers are unmirrored, share an absolute origin, and use the actual 120 × 90 mm cutting outline. The native job's 120.05 × 90.05 mm bounding box includes the outline stroke. No paste/stencil files are needed for this through-hole option.

These are native consistency/export checks. Purchased-part fit, actual module startup, the complete CAT harness, enclosure and prototype RF/audio/PTT operation retain the [existing qualification limits](../../06_OPEN_ISSUES_AND_VERIFICATION.md). No fabrication order was placed.

Keep this directory inside `hardware/`: it shares the parent `DigiBox.kicad_sym` and `DigiBox.pretty/` libraries through relative library tables. Use this project's own schematic and PCB when editing/exporting it. The existing main-project export scripts default to the original mixed board. After either circuit changes, review both variants and regenerate their affected checks/exports; never substitute one variant's manufacturing ZIP for the other.
