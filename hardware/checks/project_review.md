# Whole-project audit and refactor — v1.0

**Date:** 1 December 2026. **Verdict:** the project is internally consistent after refactoring. No confirmed new schematic/PCB connection fault was found. The frozen electrical design, component placement, native CAD libraries and routing are unchanged. This is not fabrication or universal radio/module qualification.

## Findings that remain open

| Priority | Finding | Evidence / action |
|---|---|---|
| Engineering warning | CAT is a D+-only mechanical-panel-switch path | Native traces are front-only without vias, but the complete headers/harness/contacts are not a qualified coupled USBchannel. Test actual enumeration, command and reconnect behavior. |
| Engineering warning | UART startup/suspend can command TX | A real selected DTR/RTSLOW intentionally keys hardware PTT. Generic open/HIGH startup examples do not qualify actual modules/OSdrivers. |
| Engineering warning | Composite optical/PTT drive is unqualified | Generic sweeps pass, but manufacturer test points do not guarantee every LEDcurrent/temperature/radio load. A conservative assumed-drop LEDestimate at4.35Vis9.718mA versus a10mAdatasheet test condition. |
| Assembly gap |17of37native BOMgroups lack encoded MPNs | The actual purchased generic plugs/pots/capacitors and module wiring still need matching. No live stock/lifecycle approval was performed. |
| Mechanical gap | Physical shunt/plug/enclosure fit is unqualified | Reference envelopes clear neighboring courtyards. JP3body is0.68mm from the rear edge; check shunt grip and supplier panel separation method. |

These are known limits requiring qualification, not authorization to silently redesign the frozen circuit. [Open work](../../06_OPEN_ISSUES_AND_VERIFICATION.md) records them in one place.

## Project issues fixed

1. Removed conflicting current-looking statements about paused KiCad work, absent/unrouted boards, old LEDpolarity, rejected supplies/drivers and incomplete footprint assignment.
2. Replaced the192KBdecision-history document with accepted v1.0decisions, and the182KBmixed-history manifest with current state, functional selector contacts, source hashes and file locations. The old nested manifest incorrectly described BC547Bcollector/cathode-return switching; it now agrees with BC557Bpositive-feed switching.
3. Removed34superseded whole-review outputs and old proposal/evidence directories. Kept selected package/source evidence, final validated extraction products and the approved placement baseline required by the routed checker.
4. Moved the independent connection specification to the stable `design_evidence/connections/` location and executable checks to `hardware/tools/`. Centralized the selected BC557B/FT232Rmanufacturer PDFs.
5. Replaced obsolete unrouted-only placement helpers with current routed-board geometry/mechanical checks. Repaired misleading default output paths and stale report-generator wording.
6. Added a reproducible native PCBPDFexporter: front F.Cu/F.SilkS/Edge.Cuts and mirrored-back B.Cu/B.SilkS/Edge.Cuts, losslessly combined into two A4landscape pages. Optional export/plot dependencies are documented; persistent code has no dependency on a particular `/tmp` package install.
7. Added a portable repository audit and an independent value/pin review covering all55components and33resistor/capacitor/pot values. Corrected a BC547Brecord check that previously referenced Q1instead of Q3.
8. Corrected the SPICEvalue parser so uppercase`M`means mega rather than milli. Current component values did not use that case and remain unchanged.
9. Added configurable/interpreter-relative ngspice shared-library discovery. Removed import-time execution from the schematic and native geometry checkers.
10. Preserved the clear PDFnames and common native KiCadbasename. Updated links, manifests, receipts and tool instructions. Editor/Python caches are not retained as project source.

## Overview and component summary

The Digi Box is one fully wired IEC A4landscape schematic and a100×80mm, two-layer1.6mm PCB. Native KiCad10.0.8is installed on Windows and used through WSL. External USBhub, soundcard, UART, CATcable, panel controls/LEDs and the1Sbattery remain off-board assemblies.

| Native circuit positions | Count |
|---|---:|
| Fixed resistors |22 |
| Capacitors |9 |
| Potentiometers |2 |
| Audio transformers |2 |
| Transistors |3 |
| Optocoupler |1 |
| External cable headers |12 |
| Setup jumper headers |4 |
| Functional total |55 |
| Additional mechanical mounts |4 |

There are47functional nets,149terminal entries,145connected terminals and4intentional NCs. The26small passives are1206; other components/connectors remain through-hole. All55positions have footprints. The native BOMgroups37value/footprint lines;20have encoded MPNs and17do not. [Full component table](../../03_BOM_AND_COMPONENTS.md), [BOMaudit](bom_review.json).

## Power tree

```text
PC USB → hub → UARTmodule USB5Vtakeoff → J103 +5V_PC/GND_PC
  → Q3reference/input → Q1positive driver → selector permission →4N35LED + red indicator
  → separate10kΩ green POWER indicator
PC hub CATbranch → J110CAT_VBUS → J111CAT_VBUS (not joined to +5V_PC)
Independent protected1S18650 → J112BAT_RADIO/GND_RADIO
  →4N35collector/output → R115 → Q2base; Q2sinks radio PTTto GND_RADIO
```

No onboard regulator, booster or battery charger is present. Direct CATground remains the intentional conductive exception to audio/PTTisolation. Both J105speaker conductors remain separate from PCBgrounds. Stop CATTXbefore OFF; opening D+does not cancel a retained command.

## Verification basis

- **Raw-file checks:** all149pad/net entries,55values/footprints/symbol paths, approved component/pad positions, outline, layer count and copper-domain boundaries match the saved schematic/native XML and approved baseline. Native files/libraries were compared byte-for-byte with the pre-refactor snapshot and are unchanged.
- **Independent value checks:** all33resistor/capacitor/pot values match the separate connection specification, not a table generated from the same schematic. [Per-component coverage](component_review.json) lists every one of the55positions.
- **Manufacturer manual checks:** Q1BC557B,Q3BC547BandQ2P2N2222AGuse C1/B2/E3in the cited onsemi p1package drawings. Everlight4N35p1uses1A/2K/3NC/4E/5C/6B;3/6remain floating. Bournsp1bottom-view drawing confirms separate1–4and5–8windings. These are specified-reference pinout checks, not authenticity or substitute-part qualification.
- **Other parts:** non-polar two-terminal passive pin orientation is not meaningful; values are independently checked. Generic connector/pot pin functions match the project convention and footprints; purchased mating parts remain unqualified. Datasheets and retained selection evidence document ratings/reference packages without manufacturing approval.
- **Structured extractions:** final BC557B/P2N2222AGcaches score79/100; FT232RLscores57/100. Manual PDFchecks were used rather than promoting the lower-scored FTDIcache to a complete device review. The UARTitself is off-board.
- **Deep evidence gate:** [five findings](deep_review.json) accepted, zero quarantined. All five are marked partial by the automated gate because optional PDFquote/computation execution was unavailable. The manual PDF/raw-file comparisons above are a separate stated evidence basis.

## Checks actually run

| Check | Result | Strength |
|---|---|---|
| Native schematic ERC |0violations |Saved schematic/rule consistency |
| Native PCB DRC |0violations,0unconnected,0parity |Saved copper/rule/netlist consistency; original five ignored categories unchanged |
| Independent connection graph |96checks and144conditional mode/power/selection cases pass |Logical specification only |
| All-component value/pin audit |55positions covered;33numeric values and4specified semiconductor pinouts match |Independent values plus manual manufacturer pinouts |
| Schematic analyzer |0errors;2warnings |Intentional J107contact-only header and incomplete MPNmetadata |
| Full PCB/proximity analyzer |1error candidate,2warnings |Edge/test-point heuristics triaged below |
| Cross-domain analyzer |0findings |19paired positions without MPNs could not receive MPNcomparison |
| Mechanical cross-verifier |55/55functional positions match;4orphan candidates |H1–H4are intentional PCB-only mounting holes |
| Native geometry / reference fit |0courtyard/body-label collisions;0reference plug-reserve overlaps |Reference envelopes, not physical purchased-fit tests |
| Two ideal RF-filter SPICEbenches |2pass; about−3.0107dBat1.59155MHz |Ideal unloaded passive check, not loaded audio/RFqualification |
| Focused active-LOW model |144DCcases and4transients meet declared criteria |Generic semiconductor/optical models; conditional measurement |
| Initial source-linked runner |54PTTDC and16ideal-transformer audio cases |Bounded/generic model evidence |
| Radio-side current sweep |168sensitivity cases |Imposed optical current, generic Q2, dummy loads; no universal sink rating |
| Connected system study |311electrical cases complete |Bounded USB/radio/audio/PTTmodels, not actual USB/WSJT-X/RFemulation |
| C++stock control fragments |8tests pass; recompiled and executed |Host peripheral stubs; not AVRfirmware/USBexecution |
| PCBparasitic extraction |45nets,1.858Ωaggregate traceR,29.9nHaggregate viaL |Extraction only; not a validated whole-board interconnect simulation |
| Thermal analyzer |Ran;0components assessed |No temperature or thermal-pass conclusion |
| Prior-review delta |0PCB changes |Native design/placement/copper remain unchanged |

The shared ngspice46DLLwas used successfully for project benches. The generic skill CLIrunner could not find an executable simulator; this does not erase the actual shared-library runs. PCBparasitic injection via that CLIrunner was not performed.

## PCB and signal review

382track segments total1228.077mm:1148.172mm front and79.905mm back. Signals are0.30mm, power0.50mm. There are45vias,31for ground stitching and14for transitions,0.80/0.40mm diameter/drill. Four filled ground zones preserve the full-height3mm PC/radio copper separation and four8×8mm hardware reserves. Back copper is one filled outline per domain; connected top fragments do not leave native unconnected items. Island removal and0.30mm thermal relief are enabled.

The three CATdata nets remain front-only, with lengths16.5563mm D+input,16.3492mm D+output and29.6569mm D−. These exclude cables/switch contacts. Reference-plane anti-pad/crossover gaps are explicitly measured in[pcb_routing.json](pcb_routing.json); no90Ωor complete-harness USBclaim is made. The separate CATVBUSnet remains assigned to the0.50mm Powerclass, isolated from UART5Vand battery power.

TX/RXaudio values, floating speaker input, matched range shunts, separate L/Rsumming resistors, single-control population and transformer terminations remain unchanged. The RCbenches validate an unloaded mathematical corner, not transformer saturation, weak-signal decoding, actual soundcard noise/bias or RFimmunity.

## Power and optical-drive review

The nominal PCB-related USBdraw remains about16.5mAinTX and1.42mAat normal idle, excluding USBmodules. It is not the whole hub or UARTfunction budget. The conservative UARTload bound is1.577mAat0.6V/5.25Vresistor corners, below the FTDI2mAstandard-drive test load; actual module VCCIO/wiring/startup remain to qualify.

The independent battery provides output-stage energy, but does not remove the4N35transfer requirement. With assumed0.2Vdriver and1.5VLEDdrops,4.35Vand270Ω+1%give9.718mA. This is a conditional envelope, not proof of actual driver drop or manufacturer performance below the10mAtest point. Generic-modelminimumTXLEDcurrent is about11.30mA; that difference illustrates model sensitivity rather than closing the guarantee gap. R112zero-junction-drop bound is0.1031Wat5.25V/R−1%, below the selected0.25Wnominal rating; no full-temperature/thermal-board approval follows from that arithmetic.

## False positives and reviewer overrides

- J107has no ground pin intentionally: it carries two isolated selector contact pairs and two spares. Adding a ground there would change the circuit.
- Cross-verifier H1–H4orphans are the four locked Ø3.2mmNPTHmounts, not stale electronic components. Its BAT_RADIO“component not found”decoupling note confuses a net label with a component.
- JP3andR115edge flags are broader placement heuristics. Native copper edge clearances are1.15mm and1.125mm; nominal body gaps are0.68mm and1.15mm. Native0.5mmcopper-edge DRCpasses. Actual grip and panel-separation constraints remain mechanical work.
- No dedicated test-point parts are present. Existing headers/THTjoints provide prototype access; no automated ICTcoverage was requested. This is a testability limit, not an unconnected-copper failure.
- Missing fiducial and generic part-category heuristics do not mandate extra components on this coarse1206/THThand-assembly prototype. OnboardRV1/RV2are controls, not surge varistors.

## Not performed / limits

EMCanalyzer is not installed; no EMCpre-compliance or immunity approval is claimed. Thermal analysis assessed no parts and is inconclusive. No live distributor stock/lifecycle audit was performed; purchasing credentials/stock research were not configured for this local refactor. No Gerbers/drills exist, so Gerberanalysis and fabrication release are not applicable. Generic plugs/pots and purchased components, actual selector contact mapping, battery polarity, enclosure/module packing and real radio/module behavior remain unqualified.

The project is now ready for a coherent final manufacturing/mechanical review and prototype work. It is not ready to claim universal compatibility or untested USB/radio performance. [Portable repository check](project_integrity.json), [machine-readable audit](project_review.json), [tool instructions](../tools/README.md).
