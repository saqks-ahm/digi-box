# Current source-linked simulation index — v1.0, 2026-12-01

The current native schematic uses **normal active-LOW DTR/RTS**, Q3BC547B common-base input and Q1BC557B positive LED driver. No UART inversion/high-drive programming is required by the calculated input load. Older inverted-single-NPN tables are superseded.

- [Focused active-LOW analysis](../active_low_ptt.md), [numerical results](../active_low_ptt.json):144DC cases,4transients,conservative UART load bound and nominal current accounting. Generic semiconductor/optical models are informational.
- [Connected uBITX study](system_report.md), [A4 landscape report](simulation_report.pdf), [numerical results](system_results.json):311electrical cases and8stock control-fragment tests. All accepted transients reach their requested stop time. No actual USBstack,WSJT-X,whole-radioRF or decoder emulation.
- [Initial circuit runner results](results.json):54PTTDC and16ideal-transformer audio cases refreshed for active-LOW. The isolated100Ω/1nF analytical criterion passes; generic transistor measurements do not establish hardware performance.
- [Radio-side review](../radio_ptt_review.md):current168case radio-current sensitivity study; Q2/U1output/battery/R115/R116 topology is unchanged. Actual optical transfer and external radio loading still require qualification.

Reproduce using WindowsKiCadPython/ngspice after a native schematic export. `hardware/tools/check_active_low_ptt.py`, `simulate_circuit.py` and `simulate_system.py` read the source-linked XML; `report_system_simulation.py` renders reports using matplotlib/numpy. Optional plotting dependencies are documented in hardware/tools/requirements.txt. `system_control.cpp` compiles as C++17 with explicit peripheral stubs; its8tests do not run AVRhardware or USBpackets.

Solver fallback warnings remain in numerical diagnostics. A recovered gmin/source-stepping attempt is not a terminal failure; valid vectors and completed transient time are required. No fabricated-part,USBallocation,RForfabrication qualification is claimed.
