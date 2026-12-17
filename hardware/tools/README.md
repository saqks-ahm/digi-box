# Project tools

For GitHub release assets, use `package_release.py` with one of the tags in [the release guide](../../.github/RELEASING.md). It copies reviewed manufacturing files and exports a board-only BOM from the retained native XML; it does not modify CAD. Generated packages belong in ignored `dist/` directories.

The existing CAD-specific exporters/checkers default to the original mixed board in `hardware/`. The additional all-through-hole project has independent source/export bindings in `hardware/through_hole/checks/verification.json`; open/export its own native project when working on it. The new [Minimal Through Hole v1.1](../minimal_through_hole/README.md) has a reduced circuit and its own `checks/verification.json`; use its own native project and pin schedule. The [DigiBox Simplified](../simplified/README.md) project removes hardware PTT entirely and has its own verification record. The portable `check_project.py` audits all four projects' retained source/output hashes. The fixed v1.0 component/connection checks and LionCircuits exporter do not apply to v1.1. The all-through-hole layout must not be checked against the mixed board's fixed placement baseline.

The tools read native CAD and write derived reports/PDFs. None regenerates the schematic or board. Run from any working directory; paths resolve relative to the script. Native KiCad remains the source of truth.

| Tool | Purpose | Python environment |
|---|---|---|
| `generate_pot_header_model.py` | Regenerate the shared simplified J1/J2 STEP preview; viewing the saved model needs no Python package | Python with cadquery-ocp |
| `check_project.py` | Repository links, JSON, Python syntax, required files and active hashes | Standard Python3 |
| `check_connections.py` | Independent connection record and144 conditional mode cases | Standard Python3 |
| `check_components.py` | All55positions and33 passive/pot values; cited semiconductor pinouts | Standard Python3 |
| `check_schematic.py` | Saved export/hash/ERC/netlist/margin consistency | Standard Python3 |
| `export_schematic.py` | Native ERC,XML,temporary SVGmargin check and schematic PDF | Python3with KiCadCLI |
| `export_pcb.py` | Native front/back PDFpages, lossless concatenation, export receipt | Python3with KiCadCLIandpypdfium2 |
| `export_lioncircuits.py` | Fill supplied LionCircuits XLSX templates; original mixed board, 26 SMT factory placements, 29 THT references excluded from factory assembly | Standard Python3 with KiCad CLI |
| `check_pcb_routing.py` | Native pad/net/placement/copper/domain/DRCconsistency | KiCadbundled Python withpcbnew |
| `measure_pcb_geometry.py` | Native pad/body/courtyard/reference-envelope measurements | KiCadbundled Python |
| `check_mechanical_fit.py` | Current routed-board reference plug/enclosure allowances | KiCadbundled Python |
| `simulate_circuit.py` | Source-linked passive/PTTmodel study | Python3with sharedngspice |
| `check_active_low_ptt.py` | Input-load bound,144 genericDCcases and4 transients | Python3with sharedngspice |
| `check_audio_filters.py` | Two ideal100Ω/1nFfilter checks | Python3with sharedngspice |
| `check_radio_ptt.py` | Radio-side imposed-photocurrent sensitivity | Python3with sharedngspice |
| `simulate_system.py` | Bounded connected radio/PC/audio/PTTstudy | Python3with sharedngspice |
| `report_system_simulation.py` | Simulation report PDF/plots and output receipt | Python3withmatplotlib/numpy |

`project_paths.py`, `net_connectivity.py` and `ngspice_shared.py` are support modules. The former stage-specific unrouted-board checkers and duplicate geometry helpers were removed.

Run `python3 hardware/tools/export_lioncircuits.py` to regenerate root [BOM.xlsx](../../BOM.xlsx) and [CPL.xlsx](../../CPL.xlsx) from the supplied root `LionCircuits-*.xlsx` templates. This export is specifically for SMT-only factory assembly of the original 100 × 80 mm mixed board. It does not select a final PCB variant, change CAD DNP flags, substitute parts or order assembly. The BOM preserves 55 references, with the 29 through-hole positions marked DNP for factory work; the CPL contains only the 26 fitted SMT references. Native positions are checked against all 52 corresponding front-copper pad flashes in the existing Gerber ZIP. Both workbooks retain the template upload worksheet and Guidelines, with project-specific origin, sourcing and assembly notes. Negative CPL Y coordinates match the existing absolute-origin Gerbers. The [assembly receipt](../checks/lioncircuits_assembly.json) binds templates, CAD, Gerbers, exporter and outputs. The bare-board ZIP still has no solder-paste layers; the assembler may require a native F.Paste export for stencil engineering.

## Native tools on this Windows/WSL system

KiCad 10.0is installed at `C:\Program Files\KiCad\10.0\bin`. Use its `python.exe` forpcbnewand the bundledngspiceDLL. Ordinary WSLPython does not include pcbnew. `KICAD_CLI` or `--kicad-cli PATH` overrides CLI discovery. `DIGIBOX_NGSPICE_LIBRARY` overrides shared-library discovery; otherwise the simulation wrapper first checks beside the native Python executable or the platform library loader.

Run these in order after a real schematic/layout edit:

1. Save native CAD, then `python hardware/tools/export_schematic.py` to refresh source-linked exports. For layout-only work, preserve the unchanged schematic/export receipt.
2. Refill zones in KiCad after layout changes. Run `kicad-cli pcb drc --format json --severity-all --schematic-parity -o hardware/checks/pcb_routing_drc.json hardware/digi_box.kicad_pcb`.
3. Run `check_connections.py`, `check_schematic.py` and native `check_pcb_routing.py`; a routed board must have0 unconnected items, not an ignored unrouted allowance.
4. Run native geometry/mechanical checks and export the board with `export_pcb.py`. This creates only `hardware/digi_box_pcb_layout.pdf`; temporary intermediate pages are deleted.
5. Rerun relevant simulations after electrical changes, then `report_system_simulation.py`. Generic semiconductor simulations are measurements, not hardware approval.
6. Review changed results, refresh their source bindings/manifest, then run `check_project.py`. Do not rehash a failed/stale result merely to make integrity checks pass.

Optional PDF/plot dependencies are listed in `requirements.txt`; install them in the Python environment used for those exporters (`python -m pip install -r hardware/tools/requirements.txt`). No project code depends on a hardcoded `/tmp` package installation. The native checks and portable project audit do not require these plotting packages.

The present generated PDFs remain A4 landscape. Required custom libraries and the approved placement baseline stay in the project; disposable editor caches and preview copies do not. Frozen v1.0CAD changes require engineering review; a clean repository audit alone is not fabrication release.

## Local generated files

Git retains reviewed ERC/DRC, source bindings, component/package checks, simulation summaries and report snapshots. `.gitignore` lists routine analysis intermediates that remain local. Installed `.agents/skills/` tools are also local; the root `skills.lock.json` records their exact original snapshot.

After a checkout, `check_project.py` works without those optional intermediates. Retained receipts distinguish required evidence from local intermediate hashes; a present intermediate must still match its recorded hash. `simulate_system.py` regenerates `checks/simulation/system_plot_data.json`, required as input to `report_system_simulation.py`. `simulate_circuit.py` regenerates `checks/simulation/audio_response.csv`. Run the corresponding simulation before regenerating its plots/report on a fresh checkout. `check_project.py` regenerates its own ignored `checks/project_integrity.json` report.
