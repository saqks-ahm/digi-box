# Components and footprints — v1.0

The table below describes the original mixed SMD/through-hole board. The separate [all-through-hole option](hardware/through_hole/README.md) preserves the same values and pin functions; its [passive assembly list](hardware/through_hole/passives.csv) gives the through-hole packages. The assembly option for printing is undecided. For the selected battery pigtail arrangement on either board, leave the J112 XH header unfitted and solder the matching SM lead into its existing holes, pin 1 positive and pin 2 negative, with enclosure strain relief.

The saved schematic contains55 functional component/connector positions. This table is derived from its native XML export. It is an assembly/reference list, not a stock-checked purchase order. Manufacturer selections described below must not be silently inferred for schematic properties left blank.

| Ref | Saved value | Saved footprint | Encoded MPN |
|---|---|---|---|
| C1 | 10u BP | DigiBox:C_Radial_Bipolar_D8.0mm_P3.50mm | UES1H100MPM |
| C2 | 10u BP | DigiBox:C_Radial_Bipolar_D8.0mm_P3.50mm | UES1H100MPM |
| C3 | 1n C0G | Capacitor_SMD:C_1206_3216Metric_Pad1.33x1.80mm_HandSolder | CC1206JRNPO9BN102 |
| C4 | 1n C0G | Capacitor_SMD:C_1206_3216Metric_Pad1.33x1.80mm_HandSolder | CC1206JRNPO9BN102 |
| C101 | 2u2 film | DigiBox:C_Film_RoboComp_RC3216_L22.0mm_W7.0mm_P20.00mm | Not encoded |
| C102 | 2u2 film | DigiBox:C_Film_RoboComp_RC3216_L22.0mm_W7.0mm_P20.00mm | Not encoded |
| C103 | 10u BP | DigiBox:C_Radial_Bipolar_D8.0mm_P3.50mm | UES1H100MPM |
| C110 | 100n | Capacitor_SMD:C_1206_3216Metric_Pad1.33x1.80mm_HandSolder | CC1206KRX7R9BB104 |
| C111 | 100n | Capacitor_SMD:C_1206_3216Metric_Pad1.33x1.80mm_HandSolder | CC1206KRX7R9BB104 |
| J1 | TX PANEL / VH3 | Connector_JST:JST_VH_B3P-VH_1x03_P3.96mm_Vertical | Not encoded |
| J2 | RX PANEL / VH3 | Connector_JST:JST_VH_B3P-VH_1x03_P3.96mm_Vertical | Not encoded |
| J101 | PLAYBACK | Connector_JST:JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical | Not encoded |
| J102 | RECORD MIC | Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical | Not encoded |
| J103 | UART TTL | Connector_JST:JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical | Not encoded |
| J104 | RADIO | Connector_JST:JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical | Not encoded |
| J105 | SPEAKER | Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical | Not encoded |
| J106 | PANEL LEDs | Connector_JST:JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical | Not encoded |
| J107 | CAT / PTT / OFF | Connector_JST:JST_XH_B6B-XH-A_1x06_P2.50mm_Vertical | Not encoded |
| J110 | HUB IN / XH5 | Connector_JST:JST_XH_B5B-XH-A_1x05_P2.50mm_Vertical | Not encoded |
| J111 | PANEL OUT / XH5 | Connector_JST:JST_XH_B5B-XH-A_1x05_P2.50mm_Vertical | Not encoded |
| J112 | 1S BATTERY | Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical | B2B-XH-A |
| JP1 | RX + | Connector_PinHeader_2.54mm:PinHeader_2x03_P2.54mm_Vertical | Not encoded |
| JP2 | RX - | Connector_PinHeader_2.54mm:PinHeader_2x03_P2.54mm_Vertical | Not encoded |
| JP3 | DTR 1-2 / RTS 2-3 | Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical | Not encoded |
| JP4 | OPEN | Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical | Not encoded |
| Q1 | BC557B | DigiBox:TO-92_Inline_Wide_HandSolder | BC557B |
| Q2 | P2N2222AG | DigiBox:TO-92_Inline_Wide_HandSolder | P2N2222AG |
| Q3 | BC547B | DigiBox:TO-92_Inline_Wide_HandSolder | BC547B |
| R1 | 1k | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-071KL |
| R2 | 1k | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-071KL |
| R3 | 100R | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-07100RL |
| R4 | 1k | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-071KL |
| R5 | 680R | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-07680RL |
| R6 | 100R | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-07100RL |
| R9 | 4k7 | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-074K7L |
| R15 | 1k | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-071KL |
| R16 | 4k7 | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-074K7L |
| R101 | 680R | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-07680RL |
| R110 | 470R | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-07470RL |
| R111 | 1k8 | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-071K8L |
| R112 | 270R | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-07270RL |
| R113 | 10k | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-0710KL |
| R114 | 10k | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-0710KL |
| R115 | 2k2 | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-072K2L |
| R116 | 10k | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-0710KL |
| R117 | 2k7 | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-072K7L |
| R118 | 10k | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-0710KL |
| R119 | 4k7 | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-074K7L |
| R120 | 100k | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-07100KL |
| R144 | 2k2 | Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder | RC1206FR-072K2L |
| RV1 | 10k linear | Potentiometer_THT:Potentiometer_Runtron_RM-065_Vertical | Not encoded |
| RV2 | 10k linear | Potentiometer_THT:Potentiometer_Runtron_RM-065_Vertical | Not encoded |
| T1 | 1:1 LM-NP-1001 | DigiBox:Transformer_Bourns_LM-NP-1001-B1L | LM-NP-1001-B1L |
| T2 | 1:1 LM-NP-1001 | DigiBox:Transformer_Bourns_LM-NP-1001-B1L | LM-NP-1001-B1L |
| U1 | 4N35 (Everlight) | Package_DIP:DIP-6_W7.62mm | 4N35 |

## Construction and selected references

All22 fixed resistors use1206 hand-solder pads,0.25W,1% reference parts. C3/C4are1nF50VC0G/NP0,5%,1206; C110/C111are100nF50VX7R,10%,1206. Example package references are Yageo RC1206,CC1206JRNPO9BN102andCC1206KRX7R9BB104; substitutions require the same electrical ratings/package, not just the value code.

C101/C102are2.2µF400Vnon-polar film, selected supplier reference RoboCompRC-3216; assigned20mm pitch,22×7×12mm reference body. C1/C2/C103are NichiconUES1H100MPM10µF50Vbipolar radial,3.5mm pitch. Ordinary polarized electrolytics and tantalum parts are not interchangeable with these non-polar coupling capacitors.

T1/T2are BournsLM-NP-1001-B1L1:1audio transformers. U1is Everlight 4N35DIP6. Q1onsemi BC557B,Q3onsemi BC547B and Q2onsemi P2N2222AG use C1/B2/E3 for the specified packages. Family-name substitutes may have different pin ordering. The custom wide THT footprints allow lead forming and hand soldering; actual purchased-part fit remains to check.

RV1/RV2are10klinear onboard presets. Panel alternatives use10klinear shaft pots through J1/J2VH3.96mm. Fit only one control per channel. Two Hubtronics04909VHfemale cable assemblies were selected for panel pots; matching male board headers remain required.

Other cable headers are XH2.50mm; setup shunts are2.54mm. The6-pin selector is external, ON–ON–OFF with CAT/PTT/OFF functional contact requirements. There are two dim external diffused indicators, green/red; exact LED MPNs remain open.

## Items outside the PCB population

External USBhub, soundcard, UARTmodule, protected prewired1S18650, panel switch/LEDs/pots/sockets, mating cable plugs, shunts, mounting hardware and enclosure are separate assemblies. The selected UART reference is the FlyRoboFT232RLmodule; its main header and separate RTSpad must be mapped to J103. CATINuses the selected SharviUSB-Amale/free-end cable shortened to suit; CATOUTuses the selected RoboticsDNA RDNA-E49.3panel USB-Afemale lead with its inner end terminated to XH. These do not become onboard USB receptacles.

The BMS-equipped RobomanETE0665pack is a selected supplier reference; factory plug family/polarity and protection/capacity performance are unqualified. No charger or cell holder is on the PCB. Disconnect the pack for compatible external1Scharging.

## Evidence and sourcing limits

Manufacturer PDFs are in[hardware/datasheets/](hardware/datasheets/). Current [BOM audit](hardware/checks/bom_review.json) reports20of37 unique lines with encoded MPNs;17 remain incomplete for purchasing. Blank metadata does not prevent raw netlist comparison, but does prevent treating this as an order-ready BOM. No live stock, price or replacement search was performed by this refactor.

[Per-component review](hardware/checks/component_review.json), [complete pin list](18_COMPLETE_PCB_CONNECTION_LIST.md), [hardware checks](hardware/checks/project_review.md).
