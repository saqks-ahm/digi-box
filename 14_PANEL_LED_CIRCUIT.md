# Panel indicators — v1.0, 2026-12-01

Two separate plain two-lead diffused panel LEDs: green POWER and red hardware PTT. No CAT, green-idle, activity-flasher or PCB-mounted panel LEDs. Exact LED MPNs/actual brightness remain open.

| J106 pin | Connection |
|---|---|
|1 |GND_PC, shared LED cathodes |
|2 |Green anode, supplied from+5V_PC throughR11310kΩ |
|3 |Red anode, supplied fromHW_LED_FEED throughR11410kΩ |

**Rewire the former common-anode harness.** The three-pin XH2.50mm board footprint is unchanged; its electrical polarity has changed.

Green lights whenever USB-derived PCB power exists, in CAT/PTT/OFF. Red lights steadily only while hardware PTT is commanded and selector PTT closesJ1074–6. It goes dark on release, CAT or OFF; it does not report CAT traffic or prove actual RF transmission.

Q1 BC557B supplies the optical/red feed; Q3 BC547B accepts normal active-LOW DTR/RTS. Each LED has its own10kΩ1206 resistor. Nominal illustrative currents:green≈0.30mA forVF2.0V;red≈0.29mA for a4.8V feed andVF1.9V. Actual current/brightness depends on the selected LED. [Driver and load analysis](hardware/checks/active_low_ptt.md).
