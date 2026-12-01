# Radio-side PTT sensitivity — v1.0

The retained circuit is Everlight4N35output → R1152.2kΩ → onsemi-referenceP2N2222AGbase, with R11610kΩbase-emitter bias and C110100nFbattery bypass. An independent protected1S18650supplies3.2–4.2V. The native board is routed and filled; no circuit/value change was made by this review.

The168cases in[radio_ptt_results.json](simulation/radio_ptt_results.json) vary imposed optical current, battery voltage, generic transistor gain, temperature and dummy load. An imposed0.5mAphotocurrent can operate the5mAdummy load in the generic model;0.1mAcan miss that model target. The20mAdummy-load result depends strongly on assumed gain. None establishes a universal supported radio PTTcurrent.

The battery supplies the output-stage energy but optical transfer still determines the available base drive. Everlightp4specifies its4N35saturation test at10mAinput/0.5mAcollector,25°C;CTRat10Vcollector bias is not a saturation guarantee at the cell voltage. Actual LEDcurrent/temperature, optocoupler transfer and the selected radio load must be qualified together. R115/R116junction/headroom assumptions are engineering sensitivity inputs, not a composite manufacturer guarantee.

Native terminal checks cover U1.5/BAT+,U1.4/R115,Q2base/R116,Q2emitter/GND_RADIOand Q2collector/J104PTT. U1.3/U1.6remain open; battery positive does not feed PTT_OUTdirectly. Specified semiconductor pinouts were compared with their manufacturer PDFs; actual substitute pinout and physical part fit remain to check.

The[connected study](simulation/system_report.md) separately uses bounded uBITXexternal-input models and12/13.5Vradio supply. It does not run an actual USBhost,WSJT-X,radio firmware binary or RFchain. Reproduce the focused output sweep with hardware/tools/check_radio_ptt.py using the sharedngspiceenvironment.
