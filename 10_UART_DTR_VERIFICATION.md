# UART control and voltage requirements — v1.0, 2026-12-01

Use normal **active-LOW DTR#/RTS#**. Do not invert these signals in FT_PROG. Factory-standard FT232R drive is sufficient for the calculated input load; no high-current setting is required by the PCB. If a module was previously programmed inverted for the old schematic, restore normal polarity. Never change unrelated identity/configuration fields casually.

| Interface | Requirement |
|---|---|
| J103 harness order |1+5V_PC,2GND_PC,3DTR#,4RTS#; map the actual module header/pad |
| JP3 |One shunt:1–2DTR default OR2–3RTS; never join both outputs |
| USB-derived PCB supply |4.35–5.25V design range; J103+5V is separate from the module's logic voltage |
| UART logic |Normal3.3V or5V TTL control outputs, not RS232 voltage levels |
| Asserted |LOW≤0.6V measured againstGND_PC → TX when selector permits |
| Released |HIGH≥2.2V → PTT OFF; normal3.3V/5V outputs supported as design targets |
| Intermediate band |0.6–2.2V unspecified; not a comparator with a calibrated switching voltage |
| Open input |R120 toPC_REF biases Q3/Q1 OFF; not an external5V pull-up |

Q3 BC547B is a common-base input. Its base uses R1172.7kΩ/R1111.8kΩ, nominal2.0V unloaded at5V; C111100nF filters that reference. A LOW at its emitter through R110470Ω lets it sink Q1 BC557B base current through R1194.7kΩ. R11810kΩ holds Q1 OFF when Q3 is OFF. Q1 supplies the4N35/red branches through the single selector. Both PC transistors are OFF at normal idle; the reference divider and green POWER LED still draw standby current.

[FTDI Tables5.3/5.4](https://cdn.sparkfun.com/datasheets/BreakoutBoards/DS_FT232R.pdf): standard-drive VOLmax0.6V at5V/2mA sinking,0.5V at3.3V/2mA; VOHmin2.2V at3.3V/1mA sourcing. The conservative source-linked input-current bound at0.6V is1.577mA, including1% resistor corners and5.25V USB. This is a load-line basis for using standard drive, not a pin absolute-current rating or proof of every module.

Select DTR or RTS in WSJT-X to match JP3. Software asserting the selected line keys TX; releasing it returns to RX automatically. CTS is an input and is not used. A module without the selected output exposed cannot be substituted merely because it has TXD/RXD.

Before radio connection, check startup, COM-open/close, reset, suspend/resume and USB removal with PTT safely observed. A real LOW from the module/driver will key TX; the circuit cannot distinguish it from an intentional command. A module that forces LOW during suspend is unsuitable without resolving that behaviour. No UART module has been programmed, measured or qualified in this workspace. [Analysis and limits](hardware/checks/active_low_ptt.md).
