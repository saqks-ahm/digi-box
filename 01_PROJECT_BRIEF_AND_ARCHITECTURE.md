# Project brief and architecture — v1.0

The Digi Box connects a PC running WSJT-X or other digital-mode software to a homebrew radio. It provides adjustable TX/RX audio, hardware PTT and a separately cabled CAT path. External modules remain replaceable; replacement compatibility depends on their actual electrical interface, not brand or USB connector shape.

## System connections

```text
PC USB-C cable → internal USB hub
  ├─ USB soundcard ↔ J101playback / J102microphone ↔ isolated TX/RX audio ↔ radio
  ├─ USB-UART → J103(+5V,GND,DTR#,RTS#) → hardware PTT driver ↔ radio PTT
  └─ CAT USB cable → J110 → D+-only selector path → J111 → rear CAT socket → Raduino

Independent protected1S18650 → J112 → radio-side optocoupler output / PTT base drive
```

The main PCB has no soldered USB receptacle and does not contain the hub, soundcard, UART, panel LEDs/switch or battery. It contains their headers, two1:1audio transformers, passive audio networks, onboard10kcontrols with panel alternatives, transistor/optical PTT circuitry and setup jumpers.

## Design boundaries

PC power enters through the UART module's USB5Vtakeoff at J103. CATVBUS passes between J110/J111and is not paralleled with that rail. The independent battery powers only radio-side PTT bias/base drive. It does not power USB modules and is unplugged for external charging. The PCB has no charger, booster or isolated converter.

GND_PC and GND_RADIO are separate PCB domains. T1/T2and4N35 bridge them without a PCB ground bond. J105speaker input remains a floating pair; its return is not a ground. The direct CAT USB cable can join PC/radio grounds externally, so whole-box isolation is not claimed.

Hardware PTT accepts normal active-LOW3.3V/5 V TTL DTR or RTS. JP3selects one. LOWcommands TX when the mode selector permits it; releasing the line releases hardware PTT automatically. Actual module startup/suspend behaviour must be qualified. CTS is not an output for this purpose.

## Physical implementation

The saved PCB is100 × 80 mm, two-layer1.6mmFR-4 with four M3mounting holes. It uses26top-side1206passives and through-hole larger components/connectors. Requested finish is green solder mask, white silkscreen and `Designed by VU3HZW v1.0`. Routing and separate front/back ground pours are implemented.

Front panel: TX/RXcontrols, selector, two indicators, radio MIC/PTT and RXaudio sockets. Rear: PCUSB-Cinput to the hub and CATUSB-Aoutput. Enclosure dimensions are provisional; see[PCB/panel design](04_PCB_AND_PANEL_DESIGN.md).

[Complete pins and components](18_COMPLETE_PCB_CONNECTION_LIST.md), [current audit](hardware/checks/project_review.md), [qualification limits](06_OPEN_ISSUES_AND_VERIFICATION.md).
