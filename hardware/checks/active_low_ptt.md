# Normal active-LOW PTT revision — v1.0, 2026-12-01

Implemented in the saved native schematic and routed PCB. This supersedes the inverted single-BC547B input. No FT_PROG inversion or high-drive programming is required by the new calculated input load. Standard3.3V/5V TTL DTR#/RTS# can be evaluated via unchanged JP3 selection; actual module wiring/startup is not qualified.

Q3BC547B common-base input drives Q1BC557B high-side optical/red driver. R110470Ω,R1111.8kΩ,R1172.7kΩ,R11810kΩ,R1194.7kΩ,R120100kΩ,C111100nF. These add six positions (Q3,R117–R120,C111), for55functional positions plus4M3holes. Fixed resistors and C111 use1206 hand-solder footprints; Q3uses the specified C1/B2/E3 wide THT footprint. Reference datasheets are already cached: BC547B in hardware/datasheets and BC557B in hardware/datasheets.

The nominal unloaded reference is2.0V at5V USB. A LOW at the emitter throughR110 lets Q3sink Q1base current throughR119. A released HIGH holds Q3OFF; R118holds Q1OFF. R120 biases an open signal toward the reference, rather than applying a direct5V pull-up. C111filters the reference. Both PCtransistors are OFF at normal idle, but the divider/POWER LED draw standby current. No calibration, comparator hysteresis or precisely fixed BJT threshold is claimed.

**J106 changed:**1GND_PC/common cathodes,2greenA,3redA. Rewire any former common-anode harness. J1074–6 now gates the positive optical/red feed. Radio-side4N35/Q2/1Sbattery, audio values/connections and CATD+switching remain unchanged. No bypass links restored.

| Evidence | Result | Strength / limits |
|---|---|---|
| Native KiCadERC |0violations |Saved native connectivity/rules only |
| Requirements vs native XML |145connected terminals,4NC,55positions,47functional nets; no mismatch |Pin-partition check, not electrical qualification |
| Protected prior terminals |103 connected terminals retain their prior partitions |Audio, CAT pass-through and radio-side topology comparison |
| Independent record checker |96checks and144conditional mode/power/selection cases pass |Logical graph only |
| A4 native PDF |One297×210mm landscape page; no rendered text beyond inner frame |Visual review of wire junctions, labels and pin polarities completed |
| Native PCB DRC/parity |0violations,0parity issues,0unconnected items |Routed and filled; no added DRC exclusions |
| PCB native parser |55functional+4mechanical;149pad-net entries match;0courtyard overlaps |Mated/finger access and physical fit remain open |
| Conservative UART load |≤1.577mA at0.6V,5.25VUSB,all32combinations of1% resistor corners |Q3junctions shorted and Q1base atUSB maximizes available input current; below FTDI2mA standard-drive test load |
| Reference arithmetic |Unloaded maximum2.125V at5.25V/1% corners |Below2.2V released input; loaded/temperature behaviour additionally explored in generic model |
| Focused DC model |All144 cases meet the declared model criteria |Generic transistors/LED/optical transfer; not guaranteed manufacturer corners |
| Focused transient model |TX/release,selectorOFF,10µs USB rise with HIGH/open input; all4runs complete30ms |No real UART/USB/firmware timing or optical storage qualification |
| Connected electrical study |311cases refreshed;8unchanged stock-control fragment tests rerun |Bounded uBITX electrical interfaces; not whole radio/USB/WSJT-X emulation |

Focused sweep: USB4.35/5.25V,command0/0.6/2.2/3.3/5.25V/open,−40/25/85°C,generic gain50/200 and two opposing1% resistor profiles. With assumed10% optical transfer,3.2V battery and5V/1kΩ PTT test load, ON requires optical current>8mA and PTT<0.4V; OFF requires optical current<1µA and PTT>4.9V. These criteria apply to the model, not a universal radio rating. Acceptance bands are LOW≤0.6V/HIGH≥2.2V; the intermediate band is undefined.

The10µs USB-rise examples produce only tiny modeled optical spikes (<0.002mA) and keep the modeled PTT released. They do not establish behaviour of an actual UART. A driver or module asserting real LOW at COM-open,reset or suspend will command TX. Opening the selector releases hardware PTT, but cannot cancel previously latched CAT TX. Direct CAT USB remains a conductive ground exception.

Nominal5V/25°C generic-model PCB current is about16.49mA in TX and1.41mA at idle, excluding the UART/hub/soundcard/CAT modules. See [full current accounting](../../17_USB_SIDE_LOAD_CHECK.md). Input sink current is already supplied through these PCB branches and is not an additional USB load.

New semiconductor pinout basis: [onsemiBC547B](https://www.onsemi.com/pdf/datasheet/bc546-d.pdf), [onsemiBC557B](https://www.onsemi.com/pdf/datasheet/bc556b-d.pdf); C1/B2/E3 references, actual substitute package requires its own check. [FTDI Tables5.3/5.4](https://cdn.sparkfun.com/datasheets/BreakoutBoards/DS_FT232R.pdf) support the standard-drive output test-point comparison. Manufacturer ratings/test points do not establish complete assembled-circuit performance. New resistor MPNs are reference specifications; no current stock/price or physical part qualification is claimed.

The current PCB retains100×80mm, four M3holes, the full-height3mm domain keepout and Designed by VU3HZW v1.0. It is routed with separate ground fills and printed pin legends. Current [routing checks](pcb_routing.json) verify149pad/net assignments against the unchanged schematic. [Numerical results](active_low_ptt.json), [native export receipt](export_receipt.json), [whole-project review](project_review.md). Reproduce the electrical checks with hardware/tools/check_active_low_ptt.py using the sharedngspice environment. Physical part/harness/enclosure, startup/power-budget and RF/audio qualification remain open.
