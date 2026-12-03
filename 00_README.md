# VU3HZW Digi Interface

The latest design is **Minimal Through Hole v1.1**, a separate 120 × 90 mm board with no CAT, one TX audio channel, front-panel pots only, DTR-only hardware PTT and no green power indicator. The red PTT indicator and PTT enable/OFF switch remain. Its [guide, pin schedules and verification](hardware/minimal_through_hole/README.md) describe the reduced circuit.

The two frozen v1.0 options retain their original full circuit and exports. All three projects pass native ERC, PCB DRC, connectivity and schematic-parity checks. Physical qualification and the final fabrication choice remain open.

| Assembly option | KiCad project | Manufacturing ZIP |
|---|---|---|
| v1.0 mixed SMD/through-hole, 100 × 80 mm | [Original project](hardware/digi_box.kicad_pro) | [Mixed-board Gerbers](hardware/digi_box_v1.0_gerbers.zip) |
| v1.0 all through-hole, 120 × 90 mm | [Through-hole project](hardware/through_hole/digi_box_tht.kicad_pro) | [Through-hole Gerbers](hardware/through_hole/digi_box_v1.0_through_hole_gerbers.zip) |
| **v1.1 minimal through-hole, 120 × 90 mm** | [Minimal project](hardware/minimal_through_hole/digi_box_minimal_tht.kicad_pro) | [Minimal Gerbers](hardware/minimal_through_hole/digi_box_v1.1_minimal_through_hole_gerbers.zip) |

The [through-hole option guide](hardware/through_hole/README.md) includes its drawings, passive-component list and verification records. The original native CAD and manufacturing outputs remain unchanged. The following main-project links and circuit description refer to the original v1.0 mixed board.

LionCircuits files for SMT-only assembly of the original mixed board: [BOM.xlsx](BOM.xlsx) and [CPL.xlsx](CPL.xlsx). These specify 26 factory-fitted top-side SMD parts; the through-hole parts remain for customer assembly. Select the BOM/CPL worksheet when uploading; each workbook also includes project-specific Guidelines.

| Open / read | File |
|---|---|
| KiCad project | [digi_box.kicad_pro](hardware/digi_box.kicad_pro) |
| Editable schematic | [digi_box.kicad_sch](hardware/digi_box.kicad_sch) |
| Editable routed board | [digi_box.kicad_pcb](hardware/digi_box.kicad_pcb) |
| Schematic drawing | [digi_box_schematic.pdf](hardware/digi_box_schematic.pdf) |
| Front/back PCB drawing | [digi_box_pcb_layout.pdf](hardware/digi_box_pcb_layout.pdf) |
| Gerber and drill package | [digi_box_v1.0_gerbers.zip](hardware/digi_box_v1.0_gerbers.zip) |
| Manufacturing export checks | [gerber_export.json](hardware/checks/gerber_export.json) |
| Project audit | [project_review.md](hardware/checks/project_review.md) |
| Every component and pin | [complete connection list](18_COMPLETE_PCB_CONNECTION_LIST.md) |
| Remaining qualification | [open issues](06_OPEN_ISSUES_AND_VERIFICATION.md) |

The saved KiCad schematic is the connectivity authority; the saved PCB is the layout authority. PDFs, measurements and reports are derived. Both drawings remain A4 landscape; page size is not appended to filenames. There are55 functional component/connector positions, four M3mounting holes,47 functional nets,145 connected terminals and4 intentional NCterminals.

The hub, soundcard, UART and CAT USB interface remain separate modules/cables. The PCB provides passive isolated audio, hardware PTT, controls and detachable headers. Normal active-LOW DTR/RTS operates through Q3 BC547B, Q1 BC557B,4N35 and the independently battery-powered radio-side P2N2222AG. No UART inversion is required by this design.

The single selector is CAT / PTT / OFF. It switches CATD+only and hardware-PTT optical/red feed; CATVBUS,D−,ground and shield remain continuous. Stop software CAT transmission before OFF. Direct CAT USB is a conductive exception to the audio/PTT isolation.

The Gerber/drill package has been exported using Windows KiCad 10.0.8 and checked against the unchanged native PCB. This is not a fabrication release or proof of universal module/radio compatibility. The CAT switch harness, actual modules/startup/power budget, purchased-part fit, enclosure and prototype audio/PTT/RF performance remain unqualified.

## Project organization

- Root numbered documents describe only the current v1.0 design; [design decisions](09_DESIGN_DECISIONS.md) lists the accepted choices.
- `hardware/` contains the original native CAD, shared custom libraries and drawing PDFs; `hardware/through_hole/` contains the separate all-through-hole option.
- `hardware/checks/` contains current checks, the approved placement baseline and simulation evidence.
- `hardware/datasheets/` contains manufacturer/supplier references and final structured extractions.
- `hardware/tools/` contains documented export, analysis and validation tools; see[the tool guide](hardware/tools/README.md).
- `design_evidence/connections/` contains the independent connection specification and144 conditional mode cases.
- `manifest.json` records the current state and CAD hashes. It is an index, not an alternative circuit definition.

Run `python3 hardware/tools/check_project.py` for the portable repository audit. For native KiCad and simulation commands, see[hardware/README.md](hardware/README.md). Superseded proposals, duplicate review runs and intermediate extraction artifacts have been removed.

## Git tracking

Track native CAD and custom libraries, design documents, independent requirements, project scripts, simulation sources, selected datasheets and reviewed verification snapshots. The schematic/PCB PDFs and simulation report are retained as reviewed drawings/evidence. Temporary files, installed skills and the routine intermediate outputs listed in `.gitignore` stay local. Exclusion from Git does not delete a local file.

[skills.lock.json](skills.lock.json) pins the four installed project skills to their exact Git trees in the initial commit; their upstream release/commit was not recorded. A checkout does not need these skills to open the CAD or run the portable project tools. If needed, restore the original local tools from this repository's initial snapshot with `git restore --source=7d2aea2 --worktree -- .agents/skills/`; they remain ignored and project-local. This historical copy remains available without tracking future tool changes.

Run `python3 hardware/tools/check_project.py` after a checkout. It checks retained evidence and verifies hashes of optional intermediate files when those files exist. Large plotting data and CSV intermediates can be regenerated by the simulation tools before rendering a new report; see [the tool guide](hardware/tools/README.md). The initial commit still contains the original full snapshot; Git history has not been rewritten.
