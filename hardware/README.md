# Current hardware — VU3HZW Digi Interface v1.0

Open[digi_box.kicad_pro](digi_box.kicad_pro). The saved[schematic](digi_box.kicad_sch) defines connectivity; the saved[PCB](digi_box.kicad_pcb) defines placement and copper. All three share the same basename so KiCadopens them together.

| File | Purpose |
|---|---|
| [digi_box_schematic.pdf](digi_box_schematic.pdf) | Single fully wired IECschematic |
| [digi_box_pcb_layout.pdf](digi_box_pcb_layout.pdf) | Front and mirrored-back PCBdrawings |
| `DigiBox.kicad_sym`, `DigiBox.pretty/` | Required custom symbols/footprints |
| `sym-lib-table`, `fp-lib-table` | Required project library mappings |
| [checks/project_review.md](checks/project_review.md) | Current whole-project audit and limits |
| [checks/pcb_routing.md](checks/pcb_routing.md) | Routed copper implementation |
| [checks/simulation/simulation_report.pdf](checks/simulation/simulation_report.pdf) | Bounded electrical simulation report |

The100 × 80 mm, two-layer1.6mm board has55 functional positions, four M3 holes,382 track segments,45 vias and four ground fills. Native ERC/DRC/parity/unconnected counts are zero. All149 pad/net assignments and approved placements match.26 passives are1206; other components/connectors are through-hole. Marking: **Designed by VU3HZW v1.0**.

GND_PC/GND_RADIO remain separate across the full-height3 mm copper keepout. J105speaker input floats. CATD+-only mechanical-panel switching remains the agreed topology; it is not a qualified USBdifferential channel and direct CATground is the conductive isolation exception. The radio-side PTTdriver uses an independent protected1S18650, not USBpower.

[Complete pin list](../18_COMPLETE_PCB_CONNECTION_LIST.md), [components](../03_BOM_AND_COMPONENTS.md), [open qualification](../06_OPEN_ISSUES_AND_VERIFICATION.md). No Gerbers/fabrication release exists.

`checks/` contains current evidence and an approved placement baseline; `datasheets/` contains central manufacturer references/final extractions; `tools/` contains [documented exporters and checks](tools/README.md). There is no separate exports or version-copy directory. PDFs remain A4 landscape without page-size filename suffixes. Superseded proposals/review runs, intermediate extraction tasks and redundant previews were removed.
