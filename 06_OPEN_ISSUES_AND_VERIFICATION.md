# Open issues and verification — v1.0

The circuit, footprints,100 × 80 mm placement, copper routing and ground pours are implemented. Native schematic/PCB checks pass:0 ERC,0 DRC,0 unconnected and0 schematic-parity findings. All149 pad/net assignments match the independent connection record. These establish CAD consistency, not purchased-part or radio qualification.

| Remaining item | Evidence needed before claiming it complete |
|---|---|
| CATUSBpath |Actual enumeration/commands and disconnect/reconnect with selected bridge, short final switch harness and cables; the D+-only mechanical path is not a qualified differential pair |
| UARTstartup / suspend |Actual DTR/RTSlevels and state during COMopen/close, reset, USBremoval and suspend/resume; any real LOWcan key PTT |
| WholeUSBbudget |Actual hub/module descriptors, branch and upstream current, startup/inrush/suspend, voltage drop and backfeed behavior |
| PTTdrive |Purchased4N35/Q2transfer/release at actual battery/input/temperature and supported radio PTTload; generic semiconductor models do not set a universal rating |
| Parts and harness fit |Exact plugs/pots/transformers/capacitors/transistor lead form, switch-body contact map, battery plug polarity and pin1orientation |
| Enclosure |Actual module dimensions, shunt/tool/finger access, cable bends/strain relief, panel socket rear projections and mounting hardware |
| Assembly BOM |Resolve17of37 unique native BOMlines without encoded MPNs and document the chosen control population; no live stock/lifecycle approval is implied |
| Manufacturing |Review supplier stackup/edge/panel-separation requirements and generated Gerbers/drills when that later step is authorized |
| Prototype performance |Loaded audio/weak-signal and overload behavior, TXdrive, PTTrelease and RFimmunity with representative radios/modules |

The refactor did not change electrical values or PCBplacement. No Gerbers or fabrication order were generated. The actual enclosure and wholeUSBmodule packing remain unselected/unqualified. Provisional PCB bay110 × 90 × 40 mm and whole-box180 × 140 × 50 mm are usable-space budgets only.

Tests above are builder/test-engineer work, not a request for the beginner user to provide bench measurements. The design can progress as a prototype while these limits remain explicit. See the[complete audit](hardware/checks/project_review.md) for analyzers, raw-file checks, false positives and review gaps.
