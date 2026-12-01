# Circuit operation and interface limits — v1.0

Use the[complete connection list](18_COMPLETE_PCB_CONNECTION_LIST.md) and saved schematic for actual wiring. The main PCB provides passive audio and a low-current, positive active-low hardware PTTsink; it is not a universal radio power switch.

## Power and grounds

J103supplies the PCside from the UARTmodule's USB5Vtakeoff. J112supplies the radio-side optocoupler output/base drive from a separate protected1S18650,3.2–4.2Vdesign target. BAT+does not feed the radio PTTpin. PCground and radio ground remain separate on the PCB. Neither J105speaker conductor is grounded by the PCB.

CATVBUSis a separate pass-through from J110to J111; do not parallel it with J1035Vor another hub branch. CATground remains continuous, so a connected CATcable can bypass the audio/PTTisolation externally. The battery is unplugged for compatible external charging; no PCBcharging path exists.

## Audio controls

Stereo soundcard playback channels sum through separate1kΩresistors after their coupling capacitors; do not wire L/Rdirectly together. The radio audio paths are mono. Fit either onboard or panel10kpot per channel. JP1/JP2must use the same range: SENSITIVE1–2,NORMAL3–4(default),STRONG5–6. The RXpot is after the transformer and does not protect its primary against overload. JP4is the optional2.2kΩMICload, normally open.

The100Ω/1nFnetworks have an ideal unloaded corner near1.59MHz. The audio coupling capacitors and transformer/load network set the actual low-frequency response. They do not implement AGC, a noise gate or a weak-signal threshold.

## PTT and mode behavior

Normal active-LOW DTR or RTSselected by JP3drives Q3/Q1,4N35and radio-sideQ2. HIGHor open command releases the hardware path in the design model; a real module LOWduring port-open/reset/suspend is still a transmit command. No module-startup guarantee is inferred from generic simulation.

The external selector permits CATD+or the positive optical/red feed. OFFopens both interface control paths; it cannot retract an already accepted CATTXcommand or override independent radio controls. Stop CATtransmission before OFF. Red indicates the enabled hardware command, not actual RFstatus.

For the specified onsemiQ1/Q2/Q3packages, pins1/2/3are C/B/E. Other parts sold under broad2N2222orBC54xnames can differ. Use exact manufacturer/package pinout and map every detachable cable, particularly battery polarity and UART5Vtakeoff. Actual radio PTTvoltage/current, module behavior and RF immunity remain prototype qualification items; the current design has no universal PTTsink rating.
