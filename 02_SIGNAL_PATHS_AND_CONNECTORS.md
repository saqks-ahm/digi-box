# Signal paths and connectors — v1.0

Use the[complete connection list](18_COMPLETE_PCB_CONNECTION_LIST.md) for the authoritative per-pin schedule and[KiCad schematic](hardware/digi_box.kicad_sch) for actual native net names. Cable pin numbering is a project convention and must be mapped to each real plug/module.

## Audio

TX: J101left/right playback → individual2.2µFnon-polar coupling capacitors → two1kΩsumming resistors →10kTXcontrol → T1PC winding → isolated radio winding with680Ωtermination →100Ω/10µFbipolar/1nFRF-filter network → J104MIC.

RX: J105floating speaker pair → matching JP1/JP2sensitivity shunts →10µFbipolar DCblock → T2radio winding → isolated PC winding with680Ωtermination →10kRXcontrol →100Ω/10µFbipolar/1nFnetwork → J102soundcard microphone input. JP4optionally connects the2.2kΩMICload; normally leave it open.

Fit either the onboard10kcontrol or its panel alternative for each channel, never both. J1is TX and J2is RX; pins1/2/3are GND_PC/wiper/high. The RXcontrol is after the transformer; JP1/JP2provide the primary-overload range adjustment.

## Hardware PTT and indicators

J103provides1USB5V,2GND_PC,3DTR#,4RTS#. JP3connects1–2for DTR(default) or2–3for RTS. Never short both outputs together. Normal LOWpasses through the BC547B/BC557Binput driver to the4N35LED and red indicator, subject to J107PTTpermission. The independent1Sbattery supplies isolated4N35output/Q2base drive; Q2sinks J104PTTto GND_RADIO.

J106is1GND_PC/common LED cathodes,2green POWER anode,3red hardware-PTT anode. Both have separate10kΩseries resistors. Red indicates an enabled hardware command, not CATtraffic or measured RF transmission.

## CAT and selector

J110and J111are5-pin XH2.50mm headers:1VBUS,2D−,3D+,4GND_PC,5optional shield. D−/VBUS/ground/shield pass continuously; D+travels to and from J107. There is no PCB bond from shield to either ground.

| Selector | Closed J107contacts | Result |
|---|---|---|
| CAT |1–2 |CATD+connected; hardware optical/red feed open |
| PTT |4–6 |CATD+open; selected DTR/RTS can drive hardware PTT |
| OFF |None |Both interface control paths disabled |

J107pins3/5are isolated spares. These are PCB contact functions, not a fabricated physical switch-body pin map. Stop CATtransmission before switching OFF; opening D+cannot cancel a command already retained by the radio. CATgrounds remain conductive.

## Detachable connector families

Ordinary harnesses use matched XH2.50mm male THT headers/female-contact cable plugs. J1/J2use larger VH3.96mm for panel-pot cable strength. Setup shunts use2.54mm headers. The pack mates to J112two-pin XH, with project pin1BAT+and pin2GND_RADIO. Verify the actual battery plug polarity. There is no universal color or pin-order guarantee across suppliers.

[Panel layout](04_PCB_AND_PANEL_DESIGN.md), [switch contacts](13_MODE_SELECTOR.md), [UART requirements](10_UART_DTR_VERIFICATION.md).
