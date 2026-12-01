# Implemented PTT circuit — v1.0, 2026-12-01

Use the native [KiCad schematic](hardware/digi_box.kicad_sch) as source of truth and [document18](18_COMPLETE_PCB_CONNECTION_LIST.md) for every component/pin/net. **Normal active-LOW DTR/RTS; no UART inversion or high-drive programming required by this PCB.** JP3 selects DTR or RTS. Q3 BC547B common-base input drives Q1 BC557B high-side optical/red driver. R110470Ω, R1111.8kΩ, R1172.7kΩ, R11810kΩ, R1194.7kΩ, R120100kΩ, C111100nF. R120 biases an open command OFF through PC_REF, without a direct5V pull-up on the UART.

J1074–6 gates the positive optical/red feed. **J106:1GND_PC/common cathodes,2green anode,3red anode**; rewire any former common-anode harness. Both panel resistors remain10kΩ; optical R112270Ω remains. Radio-side4N35/P2N2222AG/1Sbattery, audio and CAT D+ switching remain electrically unchanged. JP5/JP6 and driver bypass remain absent.

55 functional positions,145 connected terminals,4NC,47 functional nets; four additional M3 holes. Source-linked [active-LOW analysis](hardware/checks/active_low_ptt.md) distinguishes native checks, conservative loading arithmetic and generic simulations. Module startup/suspend, actual electrical performance, wholeUSBbudget, mated access and physical qualification remain open. The PCB is routed with filled ground pours; no fabrication release.

In PTT mode, normal UART LOW sinks a small input current through R110/Q3. The nominal2.0V base reference lets Q3 conduct with LOW, while3.3V/5V HIGH holds it OFF. Q3 pulls down the BC557B base throughR119. Q1 then sources current through selector4–6 to the270Ω optical branch and10kΩ red branch. Q1 emitter stays at+5V_PC; R118 pulls its base to the emitter at idle.

The optocoupler cathode returns toGND_PC. Its isolated output still meters battery-supplied base drive to Q2. Releasing the UART command releases hardware PTT automatically. An open command is biased OFF throughR120 to the reference. Forced startup/suspend/COM-open LOW can still key TX; no watchdog or command authentication is present.

[Values](12_PTT_STARTING_VALUES.md), [module requirements](10_UART_DTR_VERIFICATION.md), [complete PCB list](18_COMPLETE_PCB_CONNECTION_LIST.md). The frozen native circuit and its current analysis take precedence over removed proposals.
