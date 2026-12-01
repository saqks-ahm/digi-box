# Power and PTT integration — v1.0, 2026-12-01

The UART module supplies+5V_PC/GND_PC throughJ103, powering Q3/Q1, the4N35input and panel indicators. Normal active-LOW3.3V/5V TTL control operates the input; no inversion or high-drive programming is required by its calculated load. [Current estimates](17_USB_SIDE_LOAD_CHECK.md).

The protected1S18650 independently supplies only radio-side4N35output/Q2base drive, throughJ112. It is not a source for the USB hub, soundcard or UART. No booster, isolatedDC/DC, MCP100 or onboard charger. Remove both battery leads before external compatible1S charging. Battery positive never feeds the radio's PTT pin directly.

PC and radio power/grounds remain separate on thePCB, across audio transformers and4N35. Direct CAT USB is a conductive exception; opening D+ does not disconnect its ground. Do not parallel J103+5V with CAT_VBUS or another hub branch.

[Focused analysis](hardware/checks/active_low_ptt.md) is not full USB allocation, RF immunity, hardware startup or physical isolation qualification. PCB routing and ground pours are implemented; physical fit, final manufacturing review and prototype qualification remain before fabrication release.
