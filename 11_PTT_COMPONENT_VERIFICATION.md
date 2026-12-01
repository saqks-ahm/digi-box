# PTT component verification — v1.0

Manufacturer PDFs are retained in[hardware/datasheets/](hardware/datasheets/). Pin functions below were compared with the raw native schematic/PCBassignments; this establishes the specified manufacturer's package mapping, not arbitrary substitutes or purchased-part authenticity.

| Ref | Specified reference | Native pins | Manufacturer basis |
|---|---|---|---|
| Q1 |onsemi BC557BPNP |1C,2B,3E |BC556B/D Rev3,p1; TO-92Case29Style17 |
| Q3 |onsemi BC547BNPN |1C,2B,3E |BC546/D Rev8,p1; TO-92Case29Style17 |
| Q2 |onsemi P2N2222AGNPN |1C,2B,3E |P2N2222A/D Rev7,p1; TO-92Case29Style17 |
| U1 |Everlight 4N35DIP6 |1A,2K,3NC,4E,5C,6B |4N2X/4N3X/H11AX Rev7,p1; pins3/6left unconnected |

The wide THT transistor footprint follows this C/B/Eorder. Lead forming and actual body/lead fit still require checking. A2N2222-family label alone does not guarantee that package mapping. Q1/Q3are both required in the accepted normal-polarity input; they are not alternative population variants.

The FT232R2.16datasheet defines normal active-LOW DTR#/RTS#and the3.3/5Vlogic operating/test conditions. Its chip-level specifications do not prove the selected module's VCCIOjumper wiring,5Vtakeoff or startup state. [UART requirements](10_UART_DTR_VERIFICATION.md), [cached manufacturer PDF](hardware/datasheets/FT232R_v2.16.pdf).

Everlightp3gives the LEDforward-voltage test point at10mA; p4gives4N35CTR/saturation characteristics at specified input current/output voltage and temperature. Applying these numbers at a different current, saturation point or temperature requires care. The generic-model PTTresults are sensitivity checks, not a full guaranteed composite4N35/Q2transfer rating. In particular,9.72mA is the simple conservative LEDcurrent estimate at4.35Vusing assumed0.2Vdriver drop,1.5VLEDdrop and270Ω+1%; it does not establish the10mAmanufacturer test condition at that corner.

The radio-side battery supplies the collector/base-drive energy; optical LEDcurrent still controls how much the4N35can pass. The independent battery does not remove optical transfer dependence. Q2base current and the supported radio PTTload must therefore be qualified together.

[Source-linked analysis](hardware/checks/active_low_ptt.md), [per-component review](hardware/checks/component_review.json), [values](12_PTT_STARTING_VALUES.md). No sourcing, lifecycle or universal hardware qualification is implied by these pin checks.
