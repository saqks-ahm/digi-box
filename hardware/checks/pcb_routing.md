# Copper routing and ground pours — v1.0, 2026-12-01

The saved [native PCB](../digi_box.kicad_pcb) is now routed and its ground pours are filled. Native KiCad10.0.8 reports **0 violations,0 unconnected items,0 schematic-parity findings**. This completes the routing implementation step, not fabrication release or physical USB/radio qualification.

The frozen electrical schematic is unchanged. All55 circuit positions, four mounting holes, component values, footprint assignments, UUID paths,149 pad/net entries and pad/component positions match the approved placement and saved schematic XML. The100×80mm outline, two copper layers,1.6mm nominal board, header markings and **Designed by VU3HZW v1.0** inscription are retained.

## Copper implemented

| Item | Saved geometry |
|---|---|
| Tracks | 382 segments;0.30mm signal tracks and0.50mm +5V_PC/BAT_RADIO/CAT VBUS tracks |
| Vias | 45 total:31 ground stitching,14 signal/power transitions;0.80mm diameter/0.40mm drill |
| Track length | 1228.077mm total;1148.172mm front and79.905mm back |
| Ground fills | GND_PC and GND_RADIO, each on front and back; four separate zones |
| Zone clearance / minimum width | 0.25mm /0.25mm |
| Pad thermal relief | 0.30mm gap and0.30mm spokes; native thermal-spoke DRC passes |
| Ground separation | Existing full-height3mm copper rule area preserved on both layers |
| Mounting reserves | Four existing8×8mm hardware rule areas remain copper-free |

The rear/front control feeds route within the PC domain. Radio battery/PTT/MIC and floating RX winding paths remain within the radio domain. J105speaker+ and speaker− remain separate from both PCB grounds. CAT shield remains its existing separate net, not a new ground bond. Unconnected J107spares and 4N35NC/base pads are not routed. No circuit component, jumper option or power source was added.

Routing is predominantly on the front so the back ground fills remain broad. Each back domain is one filled outline; top-side fragments are connected by existing through-hole pads and ground stitching. Native connectivity has no disconnected islands. Island removal is enabled; disconnected copper is not deliberately retained. Ground stitching was added beside the CAT shield crossover to provide an adjacent alternate return path.

The sole project-setting change from the placement snapshot assigns **Net-(J110-VBUS)** to the existing **Power** class. It stays separate from +5V_PC and BAT_RADIO. All original clearances, classes, existing five ignored DRC check categories and exclusion settings are preserved. No new waiver or ignored check was introduced. Standalone KiCad saves were followed by restoring and comparing the project settings to avoid API default resets.

## CAT routing and return-path limits

The frozen circuit passes D−directly and takes D+through J107and the mechanical panel switch. It is not a conventional coupled differential-pair channel. The three PCB data nets are front-only,0.30mm wide, with **no signal vias**:

| PCB data section | Routed length |
|---|---:|
| J110D+→J107CAT-in | 16.5563mm |
| J107CAT-out→J111D+ | 16.3492mm |
| J110D−→J111D− | 29.6569mm |

These lengths exclude all cables and switch contacts. No artificial length matching or90Ω qualification is claimed. Native fill sampling at0.1mm intervals finds back-ground copper beneath139/166,140/164 and254/298 centerline samples respectively. Gaps include connector anti-pads, the VBUS launch and shield crossover; the exact samples are recorded in[the audit](pcb_routing.json). Adjacent ground stitching helps the return detour but does not make this a qualified USB channel. The nominal stackup is not an actual fabricator impedance specification. Actual CAT enumeration, command operation and disconnect/reconnect remain to test with the short final switch harness and selected modules.

## Verification basis and triage

- [Native DRC/parity](pcb_routing_drc.json):0 violations,0 unconnected items,0 parity findings, all non-ignored severities included. Existing ignored categories are missing courtyard, track endpoint centering on via, tuning profiles, footprint filters and footprint type; no exclusions were added.
- [Read-only native routing audit](pcb_routing.json), produced by[check_pcb_routing.py](../tools/check_pcb_routing.py): exact schematic XML mapping, unchanged placement/values/footprints, board/domain geometry, widths/vias, ground fills, floating speaker pair, native connectivity and source hashes. These are raw-file checks, not datasheet or bench qualification.
- [Full PCB analyzer](pcb_routing_analysis.json), enriched with the unchanged schematic analysis from the placement review. Its edge heuristics flag JP3and R115. Native geometry gives JP3pad copper1.15mm and nominal body0.68mm from the edge; R115pad copper1.125mm and nominal body1.15mm. Native edge-clearance DRC passes. The broad placement heuristic is not a copper-clearance failure; actual shunt grip and fabricator panel separation remain mechanical review items.
- The analyzer's0dedicated-test-point warning is expected: existing headers and exposed THT joints provide prototype probing; no ICT requirement or extra components were introduced. Its generic net count is not the authoritative47functional-net count.
- The front and mirrored underside native views were visually inspected and are retained as the two pages of the PCB layout PDF. Redundant PNG copies were removed during filename cleanup. The[PCB PDF](../digi_box_pcb_layout.pdf) contains two A4 landscape pages,297×210mm, with scale1.25, readable margins and the native routing title. It supersedes the placement-only PDF; the[schematic PDF](../digi_box_schematic.pdf) is unchanged.

This report covers routing implementation. The later[whole-project audit](project_review.md) records fresh native checks, simulation reruns, raw/manufacturer comparisons, false positives and review gaps. No Gerbers were generated. Purchased part/plug fit, final enclosure/module packing, complete USBpower/startup behavior and prototype audio/PTT/RFoperation remain open. Direct CATUSB remains the deliberate isolation exception.

## Reproduction

Open the saved project in Windows KiCad10.0.8. Refill zones before any later DRC/export. Run `pcb drc --format json --severity-all --schematic-parity` against the saved board, writing `hardware/checks/pcb_routing_drc.json`, then run `hardware/tools/check_pcb_routing.py` with KiCad's bundled Python. Use the current routing, geometry and mechanical-fit checkers. Superseded full review snapshots were removed; the approved placement_baseline.json retains the geometry required by the routed checker.

The PCB PDF uses native `pcb export pdf` front F.Cu/F.SilkS/Edge.Cuts and mirrored back B.Cu/B.SilkS/Edge.Cuts pages, scale1.25, border/title included, component values excluded, then lossless page concatenation. Copper geometry in the saved board is authoritative. The source/output binding is in[the routing receipt](pcb_routing_receipt.json).
