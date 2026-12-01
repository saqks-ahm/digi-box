# VU3HZW Digi Interface v1.0

The current design is a USB-connected digital-mode interface for uBITX v5 and similar homebrew radios. The electrical circuit is frozen. Its100 × 80 mm PCB is routed, with separate PC-side and radio-side ground pours. Native KiCad reports0 ERC violations,0 PCB DRC violations,0 unconnected items and0 schematic-parity findings.

| Open / read | File |
|---|---|
| KiCad project | [digi_box.kicad_pro](hardware/digi_box.kicad_pro) |
| Editable schematic | [digi_box.kicad_sch](hardware/digi_box.kicad_sch) |
| Editable routed board | [digi_box.kicad_pcb](hardware/digi_box.kicad_pcb) |
| Schematic drawing | [digi_box_schematic.pdf](hardware/digi_box_schematic.pdf) |
| Front/back PCB drawing | [digi_box_pcb_layout.pdf](hardware/digi_box_pcb_layout.pdf) |
| Project audit | [project_review.md](hardware/checks/project_review.md) |
| Every component and pin | [complete connection list](18_COMPLETE_PCB_CONNECTION_LIST.md) |
| Remaining qualification | [open issues](06_OPEN_ISSUES_AND_VERIFICATION.md) |

The saved KiCad schematic is the connectivity authority; the saved PCB is the layout authority. PDFs, measurements and reports are derived. Both drawings remain A4 landscape; page size is not appended to filenames. There are55 functional component/connector positions, four M3mounting holes,47 functional nets,145 connected terminals and4 intentional NCterminals.

The hub, soundcard, UART and CAT USB interface remain separate modules/cables. The PCB provides passive isolated audio, hardware PTT, controls and detachable headers. Normal active-LOW DTR/RTS operates through Q3 BC547B, Q1 BC557B,4N35 and the independently battery-powered radio-side P2N2222AG. No UART inversion is required by this design.

The single selector is CAT / PTT / OFF. It switches CATD+only and hardware-PTT optical/red feed; CATVBUS,D−,ground and shield remain continuous. Stop software CAT transmission before OFF. Direct CAT USB is a conductive exception to the audio/PTT isolation.

This is not a fabrication release or proof of universal module/radio compatibility. The CAT switch harness, actual modules/startup/power budget, purchased-part fit, enclosure and prototype audio/PTT/RF performance remain unqualified. No Gerbers have been generated.

## Project organization

- Root numbered documents describe only the current v1.0 design; [design decisions](09_DESIGN_DECISIONS.md) lists the accepted choices.
- `hardware/` contains native CAD, required custom libraries and the two drawing PDFs.
- `hardware/checks/` contains current checks, the approved placement baseline and simulation evidence.
- `hardware/datasheets/` contains manufacturer/supplier references and final structured extractions.
- `hardware/tools/` contains documented export, analysis and validation tools; see[the tool guide](hardware/tools/README.md).
- `design_evidence/connections/` contains the independent connection specification and144 conditional mode cases.
- `manifest.json` records the current state and CAD hashes. It is an index, not an alternative circuit definition.

Run `python3 hardware/tools/check_project.py` for the portable repository audit. For native KiCad and simulation commands, see[hardware/README.md](hardware/README.md). Superseded proposals, duplicate review runs and intermediate extraction artifacts have been removed.
