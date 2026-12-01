# PCB and enclosure panels — v1.0

Two PCB options are retained: the original **100 × 80 mm mixed board**, described below, and the separate **120 × 90 mm all-through-hole board** with its own mounting pattern, [drawings and Gerbers](hardware/through_hole/README.md). Electrical values, ports and pin functions are identical. Size the enclosure and mounting posts for the option actually ordered; the original PCB bay estimate does not apply unchanged to the larger option.

The saved[native PCB](hardware/digi_box.kicad_pcb) is100 × 80 mm, two copper layers, nominal1.6mmFR-4. Requested fabrication appearance: green solder mask, white silkscreen and `Designed by VU3HZW v1.0`. Larger components/connectors are THT;22 resistors and four small capacitors use top-side1206 hand-solder footprints. All55circuit positions and four M3 holes are placed; copper is routed and filled.

## Copper and marking

382 track segments use0.30mm signals and0.50mm power. The45 vias include31 ground stitches and14 signal/power transitions, with0.80mm diameter/0.40mm drill. Separate GND_PC/GND_RADIOzones exist on both layers, with0.25mm clearance/minimum width and0.30mm thermal gap/spokes. A3 mm full-height copper keepout separates the domains. J105speaker+/speaker−remain floating. No shield/ground or separateUSBVBUSbond was introduced.

Four locked Ø3.2mm NPTHmounts are at(5,5),(95,5),(5,75),(95,75)mm from the PCBtop-left; each reserves8×8mm for hardware. The native outline origin is(50,50)mm. Native DRCreports0 violations/0 unconnected/0 parity. [Routing evidence](hardware/checks/pcb_routing.md), [current PCB drawing](hardware/digi_box_pcb_layout.pdf).

Headers follow local circuits for short practical routes, with legends for function, pin1, signal order, power polarity and jumper settings. They are not forced into one edge row. CATheaders are near the front selector, audio/pot headers in the PCaudio area, UART/JP3near the rear and battery/PTT in the radio domain. The underside carries a mirrored wiring key. Layout remains unchanged by the project refactor.

CATdata routes are front-only without vias. D+alone passes through the mechanical panel selector; D−does not follow that harness. The complete path is not a qualified coupled90ΩUSBchannel. Anti-pad/crossover return gaps and exact trace lengths are recorded in the routing audit; actual CAToperation must be tested with the final short harness.

## Panel allocation

| Panel | Item | PCB / internal connection |
|---|---|---|
| Front | TXDRIVE10kpot |J1VH3.96mm; omit RV1when used |
| Front | RXDRIVE10kpot |J2VH3.96mm; omit RV2when used |
| Front | CAT/PTT/OFF selector |J1076-pin XH; four active wires |
| Front | Green POWER / red PTTLEDs |J106; pin1common cathodes,2greenA,3redA |
| Front | Radio MIC/PTTsocket |J104MIC/PTT/GND_RADIO |
| Front | Radio RXaudio socket |J105floating speaker pair |
| Rear | PCUSB-Cinput |Internal hub upstream connection |
| Rear | CATUSB-Afemale output |J1115-pin XH via detachable panel lead |

CATINJ110is internal from the hub. The radio connectors are on the front for short leads to the front MIC/headphone connectors of typical homebrew rigs. Proposed radio panel sockets are insulated3.5mmTRS; exact purchased models/cutouts remain open. Proposed MIC/PTTtip/ring/sleeve is MIC/PTT/GND_RADIO; proposed RXtip/sleeve is speaker+/speaker−with ring unused. These must be mapped to the actual radio cable.

## Provisional enclosure space

No enclosure is selected. Allow110 × 90 × 40 mm usable space for the PCB bay, including standoff/header/wire allowances. The whole-box working budget is180 × 140 × 50 mm usable internally, including accessory bay and panel hardware strips. These are space allowances, not proven packing or external box dimensions. [Reference fit measurements](hardware/checks/mechanical_fit.json), [space plan](hardware/checks/enclosure_space_plan.svg).

Current native copper edge clearance passes. JP3nominal body is0.68mm from the rear edge; shunt grip and the fabricator's panel separation method still need mechanical review. Physical purchased plugs, pot access, strain relief, wire bends and actual hub/soundcard/UART/battery packing are not established by courtyard checks. No Gerbers/fabrication release are included in the routing step.
