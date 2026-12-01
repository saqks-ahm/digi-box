# Hardware PTT component values — v1.0, 2026-12-01

Normal active-LOW UART input, no FT_PROG inversion. [Complete pins](18_COMPLETE_PCB_CONNECTION_LIST.md), [voltage requirements](10_UART_DTR_VERIFICATION.md), [analysis](hardware/checks/active_low_ptt.md).

| Reference | Value | Purpose |
|---|---|---|
|Q3 |BC547B NPN |Common-base TTL input; emitter receives command throughR110 |
|Q1 |BC557B PNP |High-side optocoupler/red driver |
|R110 |470Ω |UART sink-current limiting |
|R111 |1.8kΩ |Reference toGND_PC |
|R117 |2.7kΩ |+5V_PC to reference |
|R118 |10kΩ |Q1base-emitter OFF bias |
|R119 |4.7kΩ |Q3collector toQ1base |
|R120 |100kΩ |Command to reference; open-input OFF bias |
|C111 |100nF |PC reference decoupling |
|R112 |270Ω |4N35LED current limit after mode permission |
|R113/R114 |10kΩ each |Subtle green POWER / red PTT indicators |
|U1 |Everlight 4N35 |DIP6; pins3/6 NC |
|Q2 |onsemi P2N2222AG reference |Radio-side2N2222A-family NPN PTT sink |
|R115 |2.2kΩ |Radio transistor base limit |
|R116 |10kΩ |Radio transistor base-emitter OFF bias |
|C110 |100nF |Independent battery-rail bypass |

Fixed resistors:1206,0.25W,1%. C110/C111:1206,100nF50V10% X7R; transistors through-hole C1/B2/E3 for the specified onsemi parts. Confirm actual substitute pinout; the family name alone is insufficient. No bypass wire or JP5/JP6 provision remains.

Normal idle HIGH → Q3/Q1/opto/Q2OFF. LOW in PTT mode → optical/red current and Q2ON. CAT/OFF opens the optical/red positive feed. Radio supply remains a separate protected1S18650,3.2–4.2V target; its positive never connects directly to PTT_OUT. Battery removed for external charging.

These values are implemented in native KiCad. ERC/net consistency and generic-model checks are not hardware/USB/RF qualification.
