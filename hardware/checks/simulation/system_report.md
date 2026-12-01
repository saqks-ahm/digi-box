# Connected Digi Box / uBITX v5 simulation — 2026-12-01

**311 electrical cases completed and 8 stock control-fragment tests passed.** The simulation uses the current native v1.0 active-LOW Digi Box circuit, the supplied uBITX v5 microphone/speaker/control interfaces, a USB 2.0 electrical power source and parameterized external modules. The radio supply endpoints are **12 and 13.5 V**; the independent PTT battery remains **3.2–4.2 V**.

This is **not a full virtual laptop, USB stack, WSJT-X session or whole-radio RF simulation**. Semiconductor/module results are informational. Hardware, firmware binary, USB enumeration/traffic, actual ADC decoding and RF output were not exercised. [A4 landscape report](simulation_report.pdf), [audio plots](system_audio_response.png), [numerical results](system_results.json), [reference extraction](system_reference.json).

## Findings

| Finding | Result | Strength / limitation |
|---|---|---|
| Stock uBITX external PTT | A3 is INPUT_PULLUP, asserted LOW; 5 V internal pull-up modeled at20kΩ | Designer firmware + MCU datasheet; actual installed firmware/wiring unknown |
| PTT at supply corners | All 144 active model corners below 0.021 V | Generic optical/BJT models; not a manufacturer worst-case guarantee |
| Hardware release | Idle, selector OFF, USB loss and flat-battery cases release the modeled input | Accepted complete traces; real startup/suspend/RF behavior still open |
| Brief port-open assertion | It can key TX | Expected response to a real assertion; normal polarity is not a glitch filter |
| CAT disconnect | A latched CAT TX is not cancelled by opening the data path | Stock control-fragment tests; accepted user limitation |
| TX drive | High DAC level/full TX pot produces substantial Q6/modulator-model distortion | Generic Q6 and assumed modulator load; cannot specify RF purity or exact knob position |
| RX range | Full-pot gains at1.5kHz: SENSITIVE 0.734, NORMAL 0.171, STRONG 0.044 V/V | Actual passives with linear transformer model and assumed2.2kΩ card bias |
| Weak signals | Low-amplitude signals remain proportional in the linear model | No card noise/quantization or decoder; no weak-signal decoding guarantee |
| Strong RX | SENSITIVE can exceed assumed ADC levels and the transformer voltage reference | Reference screening only; nonlinear core saturation is not modeled |
| USB budget | Nominal imposed total 163.2mA; heavy/overload scenarios show budget limits | Actual module currents/descriptors/topology unknown |

## What is connected

TX: two in-phase DAC sources with source resistance → native L/R coupling/summing →10kΩ TX control → finite-loss T1 → native microphone filters → v5 R60/C60/Q6 bias/amplifier/emitter-bypass/output-coupling network. The RF modulator is represented by an **assumed1kΩ audio load**, not a diode mixer/LO/PA.

RX: a detector-audio source → assumed radio volume control and bounded LM386 model → v5 C74 speaker coupling → native paired RX ranges/C103/T2/RX control/output filtering → assumed card microphone bias and ADC input. No external speaker,8Ω and32Ω parallel loads are included in selected cases. T2's speaker return connects to radio ground in the external uBITX harness; it remains floating on the Digi Box PCB itself.

PTT: normal active-LOW DTR/RTS command → native common-base BC547B / high-side BC557B / optical-red positive-feed permission →4N35 behavioral detector → native battery-biased Q2 → Raduino5V external PTT input. Stock firmware behavior drives T/R → native-radio R1504.7kΩ/C1500.1µF/Q15/diode and an **assumed400Ω/50mH relay coil**. The mainboard's T/R connection is not the external PTT jack.

USB: host5V → assumed0.4Ω shared and0.3Ω UART-branch resistance, with imposed hub/soundcard/CAT/UART loads. UART source-current accounting is included once in host current. Loss-of-power cases turn off assumed USB-powered sources and loads. No current/voltage negotiation or USB PHY model is present.

## Models and evidence

- Native circuit source: `hardware/digi_box.kicad_sch`, SHA256 `c1aa8e67ac9d81bbd0bbc5c6aa537b5cd870c893e02fc1b807497f89b3daf421`. Export receipt/netlist checked; no CAD or value edits.
- [HF Signals v5 schematic](https://www.hfsignals.com/wp-content/uploads/2019/02/ubitx_v5.pdf) was rendered locally and visually read. Component-level extraction is retained in `system_reference.json`.
- [Stock v5.1 firmware](https://github.com/afarhan/ubitx_v5/blob/master/ubitx_v5.1_code.ino) establishes A3 PTT, input pull-up and separate T/R control. `system_control.cpp` retains GPLv3 source fragments with explicit host stubs. It does not run AVR hardware, serial USB traffic, the entire main loop or the WSJT-X program. Tests cover idle, assertion, release, CAT latch/disconnect/release and CW priority. No actual FT232R EEPROM was programmed.
- [ATmega328/P datasheet](https://docs.arduino.cc/resources/datasheets/Atmel-42735-8-bit-AVR-Microcontroller-ATmega328-328P_Datasheet.pdf): internal I/O pull-up20–50kΩ. The20kΩ model draws up to about0.25mA at5V, much less than the prior5mA dummy load. Exact external wiring may add load.
- [Bourns transformer data](https://www.bourns.com/data/global/pdfs/LMNPLP.pdf): minimum2.8H, nominal66Ω winding DCR, typical14mH leakage and9kΩ shunt-loss equivalent. This mixture forms a small-signal approximation, not a validated nonlinear manufacturer model. Turns ratio nominal1:1. The+3dBm/600Ω voltage reference is about1.095Vrms; crossing it is not a computed saturation threshold.
- [TI LM386 datasheet](https://www.ti.com/lit/ds/symlink/lm386.pdf) supports gain20/open gain pins,50kΩ input and typical4mA quiescent-current starting points. The bounded output swing/impedance/dynamic current model is approximate. The actual IC suffix matters at13.5V: -1/-3 operating maximum12V, -4 maximum18V. No radio part substitution is made.
- BJT/LED/4N35 models remain generic. Optical CTR is a sweep parameter; no datasheet100%CTR-at10V guarantee is transferred to battery voltage. Q2 charge parameters and a smooth,20mA-limited GPIO driver stabilize switching without claiming actual timing. The model does not execute firmware's50ms debounce or reproduce mechanical relay delay.

## Coverage and completion

| Analysis | Cases |
|---|---:|
| PTT DC, including explicit failure boundaries | 154 |
| TX loaded AC | 24 |
| RX loaded AC | 36 |
| TX drive transients | 24 |
| RX level/load transients | 64 |
| Combined control/power sequences | 4 |
| Imposed USB load budgets | 5 |

All accepted audio transients reached30ms and combined transients250ms. A preliminary ideal-driver transient failed convergence; its incomplete results were discarded. The simulator interface now detects aborted/short runs before any interpolation. Final results use finite generic charge/drive models and Gear integration. Raw convergence diagnostics, including recovered gmin/source-stepping attempts, are retained. Fallback warnings alone are not terminal failures; valid vectors and full transient completion are required. No incomplete transient is counted.

PTT active corners vary radio12/13.5V,battery3.2/3.7/4.2V,host4.75/5/5.25V,imposed LOW0/0.6V,assumed optical transfer1/10%,temperature0/50°C and genericQ2 gain50. The20kΩ pull-up is the strongest internal-pull-up endpoint. Additional cases cover idle HIGH3.3/2.2V,OFF,battery/USB absence,very weak optical transfer,5V idle,open command and4.35/5.5V supply sensitivities.5.5V is a stress model,not approval to exceed FT232R5.25V operation.

Audio AC covers50Hz–10kHz and several control/source/card impedances. Transients use1.5kHz and multiple amplitudes; harmonic measurements fit harmonics2–5 over the final10cycles. Strong-signal distortion and transformer-reference comparisons are model observations,not compliance limits or actual RF distortion measurements. Receiver noise/static spectra,ADC noise/quantization and a decoder are absent.

## USB power interpretation

All module current values in the budget are **assumptions**. The nominal scenario uses hub60mA,soundcard40mA,CAT30mA and UART module17mA plus native PCB/output drive. A heavier250mA card scenario is below500mA upstream but exceeds a100mA child allowance on a USB2 bus-powered hub; the exact selected hub architecture must be established. A400mA card scenario exceeds500mA upstream. Startup100mA allowances,descriptor grants,hub sequencing,inrush and actual suspend states require hardware/protocol evidence.

The released suspend example gives about1.52mA for UART+PCB with imposed0.1mA module suspend current; a held command remains well over2.5mA. This supports the need to qualify released HIGH/high-impedance suspend behaviour; it is not a measured suspend pass. See the existing [USB requirements](../../../16_USB_POWER_REQUIREMENTS.md) for primary allocation references. The USB port does not supply the radio's12–13.5V rail or its independent PTT cell.

## Remaining gaps and next decision

Keep the present circuit unchanged pending review of these results. Exact soundcard gain/full-scale/noise,current consumption,hub allocation and UART startup/output behaviour are still unknown. The Raduino source is stock reference code,not proof of the installed firmware. No full USB data/OS/CAT transport,RF mixers/filters/PA,core saturation,ground-loop/RF immunity or decoding model is available. Direct CAT USB remains a conductive ground path even when D+ is open.

This simulation does not qualify PCB routing,physical fit,Gerbers or thermal/EMC performance. The routed PCB and current native DRC/parity audit are in hardware/checks/pcb_routing.json;all unconnected items are resolved. Native schematic analyzer ran before the driver simulation; its known J107missing-ground and RV1/RV2varistor heuristics remain intentional-contact/false-positive cases. Native ERC/connectivity evidence applies to unchanged CAD and is not an electrical-performance pass. Lifecycle/stock/sourcing and physical tests were outside this simulation task.

## Reproduction

1. Export the saved native schematic with `hardware/tools/export_schematic.py`;run the schematic analyzer.
2. Run `hardware/tools/simulate_system.py` using Windows KiCad Python with numpy/ngspice.
3. Build/run `system_control.cpp` with a C++17 compiler;peripheral stubs are in the source.
4. Run `hardware/tools/report_system_simulation.py` with matplotlib/numpy.

The four `system_*.cir` decks,source/deck hashes,full numerical summaries and plot data are retained beside this report. Plot/report dependencies are listed in `hardware/tools/requirements.txt`;the native CAD remains unchanged. The source of truth remains the native KiCad file; this report generation does not edit it.
