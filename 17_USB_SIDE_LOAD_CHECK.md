# USB-side load — v1.0, 2026-12-01

The new active-LOW circuit uses Q3 BC547B and Q1 BC557B. The following5V/25°C values are **generic-model estimates**, not measured current or guaranteed maxima. [Source-linked numerical results](hardware/checks/active_low_ptt.json).

| USB current path | Hardware TX | Idle HIGH |
|---|---:|---:|
|4N35LED throughR112270Ω |13.754mA |approximately0 |
|Red LED throughR11410kΩ |0.311mA |approximately0 |
|Green POWER LED throughR11310kΩ |0.304mA |0.304mA |
|Reference supply throughR1172.7kΩ |1.356mA |1.106mA |
|Q1base/OFF-bias supply, combined throughR119 |0.769mA |approximately0 |
|**PCB+5V subtotal** |**16.495mA** |**1.410mA** |

The UART sinks about1.381mA with an ideal0V asserted command. **Do not add it again**: it comes from the reference and driver branches already counted. R118current≈0.073mA is already included in the R119row; Q1collector current is already the optical+red rows. R110/R111 dissipate current in those same paths. Transistor current is set by its surrounding circuit; there is no separate fixed transistor supply allowance.

At idle, the HIGH UART sources about0.013mA throughR120 into the reference. Counting its USB-derived output supply adds about0.013mA, giving≈1.423mA PCB-related subtotal. With selectorOFF but command heldLOW, the optical/red branches are OFF while input/driver bias still draws≈2.436mA. OFF is not a zero-power switch.

Radio-side battery current in this nominal TX model is≈1.270mA and is separate from USB. Optical transfer, battery voltage and transistor behaviour affect it; it is not a battery-life guarantee. The radio supplies its own PTT pull-up load.

The UART chip/onboardLEDs, hub, soundcard and CAT bridge draw additional current. USB power allocation, actual module draw and suspend behaviour remain unqualified. A normal configured USB2.0 port may allow up to500mA and USB3.x SuperSpeed up to900mA under their respective rules; aUSB2device does not gain900mA simply by using aUSB3socket. Hub child allocations and startup/suspend limits still apply. [USB requirements and primary sources](16_USB_POWER_REQUIREMENTS.md).
