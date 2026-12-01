# 16. Ordinary PC/laptop USB power requirements

**Current v1.0,2026-12-01.** Normal active-LOW input uses Q3 BC547B/Q1 BC557B; no FT_PROG inversion or high-drive programming required by the calculated load. Modeled PCB-related draw is≈16.50mA inTX and1.42mA at normal idle, excluding the UART chip/modules. Green/red10kΩ indicators remain. [Current accounting](17_USB_SIDE_LOAD_CHECK.md). Whole-box USB compliance remains open.

## Baseline and scope

Design for USB2.0 operation on either port type. Do not rely on USB3-only current, a charging port, USBPD, or a specially powerful computer port. USB2 peripherals remain subject to their USB2 power allowance when plugged into a standard USB3 port. [USB-IF peripheral power policy](https://compliance.usb.org/index.asp?Format=Standard&UpdateFile=Policies).

The budget covers **hub + FT232RL module + USB soundcard + hub-fed CAT load + PC-side mainPCB loads**. The protected18650 remains independent, supplying only radio-sidePTT bias/base drive and charging externally while unplugged. No battery charging from computerUSB is adopted.

## Required checks

| Condition | Design requirement |
|---|---|
| Before a USB2 function is configured | Respect its100mA allowance; hub must sequence/connect children within its own permitted allocation |
| Configured operation | Entire USB2 upstream load stays within granted power and500mA ceiling, with margin;500mA is not automatically available to each module |
| USB2 bus-powered hub | Each child branch stays within100mA. The UART branch includes FT232RL module plus PCB load throughJ103 |
| USB suspend | Relevant function and its attached circuitry meet the2.5mA total suspend budget; also check hub/other-module budgets |
| Voltage | Nominal5V is not guaranteed at the driver after cables/hub/protection drops; revise previous4.75V-at-driver assumptions where the actual permitted path is lower |
| Startup/inrush | Check descriptors, allowed startup draw, capacitance/inrush and hot-plug behaviour; a fuse label is not proof of allocation compliance |
| Power paths | No backfeeding the computer or paralleling separate hub-port VBUS outputs; account for externally powered radio/CAT behaviour |

FTDI documents the plug-in/hub/suspend rules and includes external circuitry in its function budget. [FT232R datasheet §§6.1,6.3,6.4](https://cdn.sparkfun.com/datasheets/BreakoutBoards/DS_FT232R.pdf). Final compliance must use the actual hub topology, module descriptors and electrical behaviour; the table is the design baseline, not a finished USB certification review.


## Indicators and suspend

Green alone draws≈0.30mA nominal, but the reference divider raises normal PCB idle to≈1.42mA including its tiny UART-source contribution. The entire UART function must still satisfy suspend limits. A held LOW keeps the input/driver bias active even with selectorOFF (modeledPCB≈2.44mA), and permits full optical/red current inPTTmode. Check actual HIGH/high-impedance release during suspend/resume. Do not enable a suspend pull-down merely to follow the old inverted circuit's instructions: a real LOW is now a TXcommand.

## Voltage and remaining work

FT232R's operating VCC/VCCIO maximum is5.25V. Permitted host high-VBUS handling at the selected module, cable/hub loss and actual rail behavior remain open. A resettable fuse does not regulate voltage.5.5V sensitivity calculations do not authorize that supply at the chip.

Resolve whole-hub/child running/startup/suspend budgets, actual module power paths, descriptors and prototype behavior before release. The independent protected1S battery drives only radio-side PTT and is disconnected for external charging. Direct CAT USB remains conductive. No radio modification, second panel switch, booster or onboard charger is added.
