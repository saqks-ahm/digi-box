# Accepted design decisions — v1.0

This is the current decision record, consolidated1December2026. Superseded proposals and contradictory status snapshots have been removed. The native schematic defines connectivity; the native PCB defines placement/copper. See the[complete pin list](18_COMPLETE_PCB_CONNECTION_LIST.md).

| Area | Accepted implementation |
|---|---|
| Revision / drawing |v1.0frozen circuit; single fully wired IEC A4 landscape schematic |
| PCB |100 × 80 mm,2layers,1.6mmFR-4,green mask/white silk,four M3 holes |
| Assembly |22 resistors and C3/C4/C110/C111in1206; larger components/connectors THT |
| Modules |External hub,USBsoundcard,UARTand CATcable; detachable headers, no duplicated onboard module circuitry |
| PCpower |UARTmodule USB5Vtakeoff through J103; CATVBUSseparate |
| RadioPTTpower |Independent protected prewired1S18650,3.2–4.2Vtarget,unplugged for external charging |
| Hardware PTT |Normal active-LOW3.3/5 V TTL; JP3DTR/RTS; BC547B+BC557B →4N35 → battery-sideP2N2222AG |
| PTTidle |HIGH/open command releases hardware path in the design model; real startup LOWstill keys TX |
| Selector |One user-confirmed6-pin ON–ON–OFF, ordered CAT/PTT/OFF; functional contact pairs J1071–2and4–6 |
| CATcutoff |D+only; VBUS,D−,ground,shield continuous; stop CATTXbefore OFF |
| Indicators |Dim green POWER and red enabled hardware PTT; common cathodes at J106.1;10kΩresistors; no CATLED |
| TXaudio |Passive resistive L/Rsum,10kcontrol,1:1transformer,680Ωtermination,DCblocking and100Ω/1nFfilter |
| RXaudio |Floating speaker pair,matching0/1k/4.7kranges,1:1transformer,680Ωtermination,10kcontrol,DCblocking and100Ω/1nFfilter |
| Drive controls |One onboard or panel10klinear pot per channel; panel headers VH3.96mm |
| Other headers |XH2.50mm cable headers; setup shunts2.54mm; battery project pin1BAT+ |
| Panel |Front controls/indicators/radio sockets; rear PCUSBinput and CATUSBoutput |
| Layout |Local header groups, separated ground domains, broad back fills; no common PCBground |
| Marking |Designed by VU3HZW v1.0 |
| Outputs |digi_box_schematic.pdf,digi_box_pcb_layout.pdf; A4 landscape is a page setting |

Placement refinement and routing were authorized and implemented after the electrical freeze. Native DRC/ERC/parity are clean and all149 pad/net assignments match. The project-wide refactor preserves the native CAD/library and drawing PDFbytes.

Actual module/part/harness performance, full USBbudget, enclosure packing, final manufacturing files and prototype radio/RFbehavior remain outside those CAD consistency results. [Open work](06_OPEN_ISSUES_AND_VERIFICATION.md), [project audit](hardware/checks/project_review.md).
