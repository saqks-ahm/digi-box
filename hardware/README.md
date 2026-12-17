# Hardware — VU3HZW Digi Interface

J1/J2 use the shared project-local [pot-header 3D preview](DigiBox.3dshapes/README.md). Keep that model directory with the projects; reload the board and 3D viewer after this model-path update.

Newest variant: [DigiBox Simplified](simplified/README.md) keeps the Minimal audio circuit and uses direct Raduino USB for CAT/PTT, removing the separate UART, optocoupler driver and battery. It has its own schematic, routed PCB, PDFs and BOM; no manufacturing ZIP yet. [Minimal Through Hole v1.1](minimal_through_hole/README.md) remains available with DTR hardware PTT and its own manufacturing files.

The description below applies to v1.0. This directory retains the original **100 × 80 mm mixed SMD/through-hole** option. The separate **120 × 90 mm all-through-hole** option is in [through_hole/](through_hole/README.md), with its own project, drawings and Gerber/drill ZIP. The final printing option is undecided. Both have the same circuit values and pin functions; the original native CAD and manufacturing outputs are unchanged.

For LionCircuits SMT-only assembly of the original mixed board, use root [BOM.xlsx](../BOM.xlsx) and [CPL.xlsx](../CPL.xlsx), paired with the original mixed-board Gerber ZIP. The factory fits 26 top-side 1206 resistors/capacitors; all 29 through-hole references are marked DNP for customer assembly. This is an assembly-file preparation, not a final variant selection or order. Both workbooks' Guidelines explain coordinates, DNP scope and the missing solder-paste layer in the existing bare-board ZIP. [Export checks](checks/lioncircuits_assembly.json).

Open[digi_box.kicad_pro](digi_box.kicad_pro). The saved[schematic](digi_box.kicad_sch) defines connectivity; the saved[PCB](digi_box.kicad_pcb) defines placement and copper. All three share the same basename so KiCadopens them together.

| File | Purpose |
|---|---|
| [digi_box_schematic.pdf](digi_box_schematic.pdf) | Single fully wired IECschematic |
| [digi_box_pcb_layout.pdf](digi_box_pcb_layout.pdf) | Front and mirrored-back PCBdrawings |
| [digi_box_v1.0_gerbers.zip](digi_box_v1.0_gerbers.zip) | Seven Gerber layers, separate PTH/NPTH drills and native Gerber job file |
| [checks/gerber_export.json](checks/gerber_export.json) | Export hashes, fresh DRC and native outline/hole comparison |
| `DigiBox.kicad_sym`, `DigiBox.pretty/` | Required custom symbols/footprints |
| `sym-lib-table`, `fp-lib-table` | Required project library mappings |
| [checks/project_review.md](checks/project_review.md) | Current whole-project audit and limits |
| [checks/pcb_routing.md](checks/pcb_routing.md) | Routed copper implementation |
| [checks/simulation/simulation_report.pdf](checks/simulation/simulation_report.pdf) | Bounded electrical simulation report |

The100 × 80 mm, two-layer1.6mm board has55 functional positions, four M3 holes,382 track segments,45 vias and four ground fills. Native ERC/DRC/parity/unconnected counts are zero. All149 pad/net assignments and approved placements match.26 passives are1206; other components/connectors are through-hole. Marking: **Designed by VU3HZW v1.0**.

GND_PC/GND_RADIO remain separate across the full-height3 mm copper keepout. J105speaker input floats. CATD+-only mechanical-panel switching remains the agreed topology; it is not a qualified USBdifferential channel and direct CATground is the conductive isolation exception. The radio-side PTTdriver uses an independent protected1S18650, not USBpower.

[Complete pin list](../18_COMPLETE_PCB_CONNECTION_LIST.md), [components](../03_BOM_AND_COMPONENTS.md), [open qualification](../06_OPEN_ISSUES_AND_VERIFICATION.md). Gerbers and drills are exported; no fabrication order or physical qualification is implied.

The ZIP contains only the ten native manufacturing files, without nested folders. Copper, mask, silkscreen, outline and drills use a common absolute origin. Every hole matches the saved PCB at the Excellon export precision; the cutting outline is exactly 100 × 80 mm. Native job metadata includes the outline stroke in its 100.05 × 80.05 mm bounding box. Use the `Edge.Cuts` centerlines for the physical board size. Order settings: two-layer FR-4, nominal 1.6 mm, green mask, white silkscreen, 35 µm outer copper and lead-free HASL. Paste/stencil files are outside this bare-PCB package. Native CAD and existing drawing PDFs were not changed by export.

`checks/` contains current evidence and an approved placement baseline; `datasheets/` contains central manufacturer references/final extractions; `tools/` contains [documented exporters and checks](tools/README.md). There is no separate exports or version-copy directory. PDFs remain A4 landscape without page-size filename suffixes. Superseded proposals/review runs, intermediate extraction tasks and redundant previews were removed.
