# Mode selector and contact requirements — v1.0

The selected external switch reference is the Robocraze6-pin slide switch, supplier identifier TIFEC0369. The user confirmed ON–ON–OFFoperation. Keep one selector only, with CAT / PTT / OFFfunctional order. No extra relay, USBswitch IC or radio modification is part of the design.

| Position | Required PCB contact closure | Hardware behavior |
|---|---|---|
| CAT |J1071–2only |CATD+connected; optical/red positive feed disabled |
| PTT |J1074–6only |CATD+open; DTR/RTScontrols enabled optical/red path |
| OFF |Neither |Both interface control paths disabled |

J107has six2.50mmXHpositions, with3/5isolated spares. This table defines the PCBharness functions. It does not assume the physical switch-body terminal numbering or bridge order; map the actual part when building the harness. The user-confirmed ON–ON–OFFfunction is not being reopened as a sourcing question.

Only CATD+is cut. CATVBUS,D−,ground and optional shield stay connected through J110/J111. An OFFtransition does not cancel an already accepted CATTXcommand, so stop software transmission before OFF. Direct CATgrounds remain an isolation exception.

The panel-switch D+wires are an intentional USBchannel discontinuity. Keep the final harness short and test actual CATenumeration/command/reconnect behavior. Neither a six-pin shape nor native DRCqualifies the complete USBpath. No current store stock/price or alternative-switch search was performed during the project refactor.
