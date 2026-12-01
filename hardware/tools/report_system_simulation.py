"""Create an A4-landscape scientific report from the saved connected study.

Requires matplotlib/numpy. Writes no CAD. Temporary package installs are optional.
"""
import hashlib
import json
import math
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np

HW = Path(__file__).resolve().parents[1]
OUT = HW / 'checks' / 'simulation'


def main():
    r = json.loads((OUT/'system_results.json').read_text())
    d = json.loads((OUT/'system_plot_data.json').read_text())
    control = json.loads((OUT/'system_control_results.json').read_text())
    current = hashlib.sha256((HW/'digi_box.kicad_sch').read_bytes()).hexdigest()
    assert current == r['schematic_sha256']
    assert r['transient_completion_checked']
    assert all(x['simulation_end_s'] >= .03 - 1e-9 for k in ['TX_transient','RX_transient'] for x in r[k])
    assert all(x['simulation_end_s'] >= .25 - 1e-9 for x in r['system_transient'])
    active = [x for x in r['ptt_DC'] if 'case' not in x]
    counts = {k:len(r[k]) for k in ['ptt_DC','TX_AC','RX_AC','TX_transient','RX_transient','system_transient','USB_budgets']}
    total = sum(counts.values())
    tx = [x for x in r['TX_AC'] if x['radio']==12 and x['rsource']==100]
    rx = [x for x in r['RX_AC'] if x['radio']==12 and x['assumed_card_bias_ohm']==2200 and x['rxpot']==1]
    worst_ptt = max(x['PTT_V'] for x in active)
    nom_usb = r['USB_budgets'][0]['host_total_mA']
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,
                         'axes.grid':True,'grid.alpha':.2,'axes.spines.top':False,
                         'axes.spines.right':False,'savefig.dpi':180})
    pages = []
    def page(title, subtitle):
        f=plt.figure(figsize=(297/25.4,210/25.4))
        f.text(.07,.94,title,fontsize=19,weight='bold',color='#18344b')
        f.text(.07,.905,subtitle,fontsize=9,color='#52616b')
        f.text(.07,.04,'VU3HZW Digi Interface v1.0 active-LOW | 1 December 2026 | Electrical models; no physical qualification',fontsize=8,color='#52616b')
        f.text(.91,.04,str(len(pages)+1),fontsize=8)
        pages.append(f)
        return f

    f=page('Connected Digi Box / uBITX v5 study','Radio supply: 12 and 13.5 V | PC: bounded USB 2.0 power source | Independent PTT battery: 3.2–4.2 V')
    lines=[
        ('Result',f'{total} electrical cases completed; {control["stock_control_fragment_tests"]} stock control-fragment tests passed.'),
        ('PTT',f'All {len(active)} active uBITX model corners pulled external PTT below {worst_ptt:.3f} V.'),
        ('Connection','Stock external PTT is Raduino A3 with a 5 V pull-up, not the mainboard T/R relay-driver pin.'),
        ('TX audio','The model shows microphone-amplifier distortion at excessive drive. Keep drive adjustable.'),
        ('RX audio','NORMAL retains useful attenuation. SENSITIVE is for lower levels; strong audio can exceed assumed ADC limits.'),
        ('USB power',f'One imposed module-load example uses {nom_usb:.1f} mA. Actual module loads and allocations remain unknown.'),
        ('Status','Revised active-LOW circuit read from saved KiCad; the simulation did not edit its source.'),
    ]
    y=.82
    for label,value in lines:
        f.text(.07,y,label,weight='bold',fontsize=11)
        f.text(.23,y,'\n'.join(textwrap.wrap(value,91)),fontsize=11,va='top')
        y-=.083
    f.text(.07,.16,'What this report cannot establish',fontsize=12,weight='bold',color='#974320')
    f.text(.07,.115,'No virtual laptop/USB enumeration, WSJT-X run, complete radio RF simulation, real ADC decoding,\nEMC test or prototype measurement was performed. Semiconductor and module results are informational.',fontsize=10)

    f=page('Loaded audio frequency response','Real winding resistance and inductance added; small-signal linear transformer equivalent, not a nonlinear core model')
    ax=f.add_axes([.09,.20,.38,.60]); bx=f.add_axes([.57,.20,.36,.60])
    for k,x in d['ac'].items():
        if k.startswith('TX_'):
            ax.semilogx(x['frequency_Hz'],20*np.log10(x['MIC_V_per_V']),label=k.replace('TX_pot_','Pot '))
        elif k.endswith('_pot_1'):
            bx.semilogx(x['frequency_Hz'],20*np.log10(x['ADC_per_SPK']),label=k.split('_')[1])
    ax.set(xlim=(100,5000),xlabel='Frequency (Hz)',ylabel='Radio MIC / each DAC channel (dB)',title='TX: both playback channels equal and in phase')
    bx.set(xlim=(100,5000),xlabel='Frequency (Hz)',ylabel='ADC input / radio SPK (dB)',title='RX: full RX pot, assumed 2.2 kΩ card bias')
    ax.legend(fontsize=9);bx.legend(fontsize=9)
    f.text(.09,.105,'The sound-card source/load and radio modulator load are assumptions. Curves do not predict RF output or decoding.\nBourns model: L=2.8 H, DCR=66 Ω per winding, typical leakage=14 mH, shunt-loss equivalent=9 kΩ.',fontsize=9)

    f=page('Connected PTT switching sequences','Every trace reached 250 ms. Waveforms show model behavior; they do not qualify actual GPIO, optocoupler or relay timing.')
    names=['normal','selector_OFF','USB_loss','port_open_pulse']
    titles=['Normal command and release','Selector OFF during a held command','USB supply lost during TX','Port-open assertion can key TX']
    for i,(name,title) in enumerate(zip(names,titles)):
        ax=f.add_subplot(2,2,i+1)
        x=d['waves']['system_'+name];t=np.array(x['time_s'])*1000
        # PTT native net varies with netlist ordering: key is the first voltage vector.
        ptt_key=next(k for k in x if k.startswith('v(n'))
        ax.plot(t,x['v(cmd_source)'],label='Configured UART command',lw=1.4)
        ax.plot(t,x[ptt_key],label='External PTT (LOW = key)',lw=1.4)
        ax.plot(t,x['v(radio_tr,rg)'],label='Raduino T/R (HIGH = TX)',lw=1.3)
        ax.set(xlim=(0,175),ylim=(-.25,5.5),xlabel='Time (ms)',ylabel='Voltage (V)',title=title)
        if i==0:ax.legend(fontsize=7,loc='lower right')
    f.subplots_adjust(left=.09,right=.95,bottom=.13,top=.82,hspace=.55,wspace=.25)

    f=page('TX drive and microphone-amplifier overload','1.5 kHz test tones; generic Q6 transistor and assumed 1 kΩ modulator load. Distortion numbers are illustrative.')
    ax=f.add_axes([.09,.28,.40,.52]);bx=f.add_axes([.59,.28,.33,.52])
    for pot in [.1,1]:
        x=d['waves']['TX_pot_'+str(pot)]
        t=np.array(x['time_s'])*1000
        ax.plot(t,x['modulator_V'],label='TX pot '+str(int(pot*100))+'%')
    ax.set(xlabel='Time (ms)',ylabel='Modeled modulator audio (V)',title='Each DAC channel: 1 Vrms; radio: 12 V')
    ax.legend(fontsize=9)
    subset=[x for x in r['TX_transient'] if x['radio']==12 and x['DAC_each_channel_Vrms']==1]
    bx.plot([100*x['txpot'] for x in subset],[x['modulator']['THD_2_to_5_percent'] for x in subset],'o-',color='#b14e29')
    bx.set(xlabel='TX pot fraction (%)',ylabel='Harmonics 2–5 / fundamental (%)',title='Model shows increasing overdrive')
    f.text(.09,.15,'Use the plot to identify the need for drive adjustment, not to set a guaranteed knob position.\nIt excludes the RF balanced modulator, PA, antenna, real transformer nonlinearity and actual sound-card DAC.',fontsize=10)

    f=page('RX range, weak signals and overload','Speaker-only output load unless stated; RX pot full. Sound-card full-scale examples are assumptions, not selected-module ratings.')
    ax=f.add_axes([.09,.25,.38,.55]);bx=f.add_axes([.57,.25,.36,.55])
    for name in ['SENSITIVE','NORMAL','STRONG']:
        subset=[x for x in r['RX_transient'] if x['radio']==12 and x['rxpot']==1 and x['range']==name and x['external_speaker_load_ohm']==1e12]
        subset.sort(key=lambda x:x['SPK']['AC_rms_V'])
        sx=[x['SPK']['AC_rms_V'] for x in subset]
        ax.loglog(sx,[x['ADC']['AC_rms_V'] for x in subset],'o-',label=name)
        bx.loglog(sx,[x['T2_primary']['AC_rms_V'] for x in subset],'o-',label=name)
    for val in [.1,.5]:ax.axhline(val,ls='--',lw=1,color='#777777');ax.text(.001,val*1.08,f'Assumed ADC {val} Vrms',fontsize=8)
    bx.axhline(math.sqrt(.002*600),ls='--',color='#b14e29',label='+3 dBm / 600 Ω voltage reference')
    ax.set(xlabel='Delivered radio SPK (Vrms)',ylabel='ADC input (Vrms)',title='Lower levels remain proportional in this model')
    bx.set(xlabel='Delivered radio SPK (Vrms)',ylabel='T2 primary (Vrms)',title='Linear model cannot predict core saturation')
    ax.legend(fontsize=8);bx.legend(fontsize=7)
    f.text(.09,.12,'No AGC, noise gate, receiver noise spectrum, ADC noise floor or WSJT-X decoder is included.\nCrossing the transformer reference flags a measurement need; it is not a simulated saturation threshold.',fontsize=10)

    f=page('USB 2.0 power: imposed load scenarios','Actual hub, sound card and CAT power were not measured. 500 mA is not an automatic allocation to every device.')
    ax=f.add_axes([.09,.32,.47,.48]);bx=f.add_axes([.66,.32,.27,.48])
    budgets=r['USB_budgets'][:3];positions=np.arange(3);bottom=np.zeros(3)
    for key,label in [('assumed_hub_mA','Hub'),('assumed_soundcard_mA','Sound card'),('assumed_CAT_mA','CAT'),('UART_plus_PCB_branch_mA','UART + PCB')]:
        values=np.array([x[key] for x in budgets]);ax.bar(positions,values,bottom=bottom,label=label);bottom+=values
    ax.axhline(500,color='#b14e29',ls='--',label='Configured USB 2.0 ceiling')
    ax.set_xticks(positions,['Nominal assumed','Heavy card','Overload']);ax.set(ylabel='Upstream current (mA)',ylim=(0,730));ax.legend(fontsize=8)
    nominal=r['USB_budgets'][0]
    bx.bar(['UART + PCB','Sound card','CAT'],[nominal['UART_plus_PCB_branch_mA'],40,30],color='#397994')
    bx.axhline(100,color='#b14e29',ls='--');bx.set(ylabel='Child-branch current (mA)',ylim=(0,125),title='Bus-powered hub example')
    bx.tick_params(axis='x',labelrotation=20)
    f.text(.09,.17,'A 250 mA sound card can exceed a USB 2.0 bus-powered-hub child allowance even when the upstream sum is below 500 mA.\nA released suspend example gives ~1.52 mA for UART + PCB; a held LOW example remains above 2.5 mA.\nThese are load-envelope examples, not enumeration, allocation, suspend or USB signal-integrity tests.',fontsize=10)

    f=page('Coverage, fidelity and remaining evidence','This is the complete connected study that the available electrical models support. It is not a fabrication qualification.')
    left=[('Native circuit','All fitted resistor/capacitor values, pots, transformers, optical/PTT stages and port nodes from checked KiCad XML.'),
          ('Radio reference','Supplied v5 PDF visually read. Stock firmware maps PTT to A3 INPUT_PULLUP and T/R to GPIO D7.'),
          ('Control source','Eight host tests use actual stock startTx, stopTx, checkPTT and CAT fragments with peripheral stubs.'),
          ('Completion',f'{counts["ptt_DC"]} DC, {counts["TX_AC"]+counts["RX_AC"]} AC, {counts["TX_transient"]+counts["RX_transient"]} audio transient, {counts["system_transient"]} combined transient and {counts["USB_budgets"]} power cases.'),
          ('Integrity','Source hashes retained; all accepted transients reached their requested stop time. No CAD writes during simulation.')]
    y=.81
    for label,content in left:
        f.text(.07,y,label,weight='bold',fontsize=10)
        f.text(.25,y,'\n'.join(textwrap.wrap(content,89)),fontsize=10,va='top');y-=.105
    f.text(.07,.23,'Still required',weight='bold',fontsize=11,color='#974320')
    f.text(.07,.185,'Actual module identification, UART startup/loaded-level, USB power/voltage and suspend checks,\nreal PTT and audio/RF prototype tests, final physical part mapping and routing before fabrication review.\nAt 13.5 V, verify the radio LM386 suffix: -1/-3 have a 12 V operating maximum; -4 supports 18 V.\nThe unspecified LM386 symbol cannot establish which version is fitted.',fontsize=10,va='top')

    pdfpath=OUT/'simulation_report.pdf'
    with PdfPages(pdfpath,metadata={'Title':'VU3HZW Digi Box connected electrical simulation','Author':'VU3HZW project','Subject':'Bounded electrical simulation; A4 landscape; not USB/RF emulation'}) as pdf:
        for fig in pages:pdf.savefig(fig)
    pages[1].savefig(OUT/'system_audio_response.png',dpi=180)
    for fig in pages:plt.close(fig)

    md=f'''# Connected Digi Box / uBITX v5 simulation — 2026-12-01

**{total} electrical cases completed and 8 stock control-fragment tests passed.** The simulation uses the current native v1.0 active-LOW Digi Box circuit, the supplied uBITX v5 microphone/speaker/control interfaces, a USB 2.0 electrical power source and parameterized external modules. The radio supply endpoints are **12 and 13.5 V**; the independent PTT battery remains **3.2–4.2 V**.

This is **not a full virtual laptop, USB stack, WSJT-X session or whole-radio RF simulation**. Semiconductor/module results are informational. Hardware, firmware binary, USB enumeration/traffic, actual ADC decoding and RF output were not exercised. [A4 landscape report](simulation_report.pdf), [audio plots](system_audio_response.png), [numerical results](system_results.json), [reference extraction](system_reference.json).

## Findings

| Finding | Result | Strength / limitation |
|---|---|---|
| Stock uBITX external PTT | A3 is INPUT_PULLUP, asserted LOW; 5 V internal pull-up modeled at20kΩ | Designer firmware + MCU datasheet; actual installed firmware/wiring unknown |
| PTT at supply corners | All {len(active)} active model corners below {worst_ptt:.3f} V | Generic optical/BJT models; not a manufacturer worst-case guarantee |
| Hardware release | Idle, selector OFF, USB loss and flat-battery cases release the modeled input | Accepted complete traces; real startup/suspend/RF behavior still open |
| Brief port-open assertion | It can key TX | Expected response to a real assertion; normal polarity is not a glitch filter |
| CAT disconnect | A latched CAT TX is not cancelled by opening the data path | Stock control-fragment tests; accepted user limitation |
| TX drive | High DAC level/full TX pot produces substantial Q6/modulator-model distortion | Generic Q6 and assumed modulator load; cannot specify RF purity or exact knob position |
| RX range | Full-pot gains at1.5kHz: SENSITIVE {rx[0]['SPK_to_ADC_gain_1500Hz']:.3f}, NORMAL {rx[1]['SPK_to_ADC_gain_1500Hz']:.3f}, STRONG {rx[2]['SPK_to_ADC_gain_1500Hz']:.3f} V/V | Actual passives with linear transformer model and assumed2.2kΩ card bias |
| Weak signals | Low-amplitude signals remain proportional in the linear model | No card noise/quantization or decoder; no weak-signal decoding guarantee |
| Strong RX | SENSITIVE can exceed assumed ADC levels and the transformer voltage reference | Reference screening only; nonlinear core saturation is not modeled |
| USB budget | Nominal imposed total {nom_usb:.1f}mA; heavy/overload scenarios show budget limits | Actual module currents/descriptors/topology unknown |

## What is connected

TX: two in-phase DAC sources with source resistance → native L/R coupling/summing →10kΩ TX control → finite-loss T1 → native microphone filters → v5 R60/C60/Q6 bias/amplifier/emitter-bypass/output-coupling network. The RF modulator is represented by an **assumed1kΩ audio load**, not a diode mixer/LO/PA.

RX: a detector-audio source → assumed radio volume control and bounded LM386 model → v5 C74 speaker coupling → native paired RX ranges/C103/T2/RX control/output filtering → assumed card microphone bias and ADC input. No external speaker,8Ω and32Ω parallel loads are included in selected cases. T2's speaker return connects to radio ground in the external uBITX harness; it remains floating on the Digi Box PCB itself.

PTT: normal active-LOW DTR/RTS command → native common-base BC547B / high-side BC557B / optical-red positive-feed permission →4N35 behavioral detector → native battery-biased Q2 → Raduino5V external PTT input. Stock firmware behavior drives T/R → native-radio R1504.7kΩ/C1500.1µF/Q15/diode and an **assumed400Ω/50mH relay coil**. The mainboard's T/R connection is not the external PTT jack.

USB: host5V → assumed0.4Ω shared and0.3Ω UART-branch resistance, with imposed hub/soundcard/CAT/UART loads. UART source-current accounting is included once in host current. Loss-of-power cases turn off assumed USB-powered sources and loads. No current/voltage negotiation or USB PHY model is present.

## Models and evidence

- Native circuit source: `hardware/digi_box.kicad_sch`, SHA256 `{current}`. Export receipt/netlist checked; no CAD or value edits.
- [HF Signals v5 schematic](https://www.hfsignals.com/wp-content/uploads/2019/02/ubitx_v5.pdf) was rendered locally and visually read. Component-level extraction is retained in `system_reference.json`.
- [Stock v5.1 firmware](https://github.com/afarhan/ubitx_v5/blob/master/ubitx_v5.1_code.ino) establishes A3 PTT, input pull-up and separate T/R control. `system_control.cpp` retains GPLv3 source fragments with explicit host stubs. It does not run AVR hardware, serial USB traffic, the entire main loop or the WSJT-X program. Tests cover idle, assertion, release, CAT latch/disconnect/release and CW priority. No actual FT232R EEPROM was programmed.
- [ATmega328/P datasheet](https://docs.arduino.cc/resources/datasheets/Atmel-42735-8-bit-AVR-Microcontroller-ATmega328-328P_Datasheet.pdf): internal I/O pull-up20–50kΩ. The20kΩ model draws up to about0.25mA at5V, much less than the prior5mA dummy load. Exact external wiring may add load.
- [Bourns transformer data](https://www.bourns.com/data/global/pdfs/LMNPLP.pdf): minimum2.8H, nominal66Ω winding DCR, typical14mH leakage and9kΩ shunt-loss equivalent. This mixture forms a small-signal approximation, not a validated nonlinear manufacturer model. Turns ratio nominal1:1. The+3dBm/600Ω voltage reference is about1.095Vrms; crossing it is not a computed saturation threshold.
- [TI LM386 datasheet](https://www.ti.com/lit/ds/symlink/lm386.pdf) supports gain20/open gain pins,50kΩ input and typical4mA quiescent-current starting points. The bounded output swing/impedance/dynamic current model is approximate. The actual IC suffix matters at13.5V: -1/-3 operating maximum12V, -4 maximum18V. No radio part substitution is made.
- BJT/LED/4N35 models remain generic. Optical CTR is a sweep parameter; no datasheet100%CTR-at10V guarantee is transferred to battery voltage. Q2 charge parameters and a smooth,20mA-limited GPIO driver stabilize switching without claiming actual timing. The model does not execute firmware's50ms debounce or reproduce mechanical relay delay.

## Coverage and completion

| Analysis | Cases |
|---|---:|
'''
    for label,key in [('PTT DC, including explicit failure boundaries','ptt_DC'),('TX loaded AC','TX_AC'),('RX loaded AC','RX_AC'),('TX drive transients','TX_transient'),('RX level/load transients','RX_transient'),('Combined control/power sequences','system_transient'),('Imposed USB load budgets','USB_budgets')]:
        md+=f'| {label} | {counts[key]} |\n'
    md+='''
All accepted audio transients reached30ms and combined transients250ms. A preliminary ideal-driver transient failed convergence; its incomplete results were discarded. The simulator interface now detects aborted/short runs before any interpolation. Final results use finite generic charge/drive models and Gear integration. Raw convergence diagnostics, including recovered gmin/source-stepping attempts, are retained. Fallback warnings alone are not terminal failures; valid vectors and full transient completion are required. No incomplete transient is counted.

PTT active corners vary radio12/13.5V,battery3.2/3.7/4.2V,host4.75/5/5.25V,imposed LOW0/0.6V,assumed optical transfer1/10%,temperature0/50°C and genericQ2 gain50. The20kΩ pull-up is the strongest internal-pull-up endpoint. Additional cases cover idle HIGH3.3/2.2V,OFF,battery/USB absence,very weak optical transfer,5V idle,open command and4.35/5.5V supply sensitivities.5.5V is a stress model,not approval to exceed FT232R5.25V operation.

Audio AC covers50Hz–10kHz and several control/source/card impedances. Transients use1.5kHz and multiple amplitudes; harmonic measurements fit harmonics2–5 over the final10cycles. Strong-signal distortion and transformer-reference comparisons are model observations,not compliance limits or actual RF distortion measurements. Receiver noise/static spectra,ADC noise/quantization and a decoder are absent.

## USB power interpretation

All module current values in the budget are **assumptions**. The nominal scenario uses hub60mA,soundcard40mA,CAT30mA and UART module17mA plus native PCB/output drive. A heavier250mA card scenario is below500mA upstream but exceeds a100mA child allowance on a USB2 bus-powered hub; the exact selected hub architecture must be established. A400mA card scenario exceeds500mA upstream. Startup100mA allowances,descriptor grants,hub sequencing,inrush and actual suspend states require hardware/protocol evidence.

The released suspend example gives about1.52mA for UART+PCB with imposed0.1mA module suspend current; a held command remains well over2.5mA. This supports the need to qualify released HIGH/high-impedance suspend behaviour; it is not a measured suspend pass. See the existing [USB requirements](../../../16_USB_POWER_REQUIREMENTS.md) for primary allocation references. The USB port does not supply the radio's12–13.5V rail or its independent PTT cell.

## Remaining gaps and next decision

Keep the present circuit unchanged pending review of these results. Exact soundcard gain/full-scale/noise,current consumption,hub allocation and UART startup/output behaviour are still unknown. The Raduino source is stock reference code,not proof of the installed firmware. No full USB data/OS/CAT transport,RF mixers/filters/PA,core saturation,ground-loop/RF immunity or decoding model is available. Direct CAT USB remains a conductive ground path even when D+ is open.

This simulation does not qualify PCB routing,physical fit,Gerbers or thermal/EMC performance. The routed PCB and current native DRC/parity audit are in hardware/checks/pcb_routing.json;all unconnected items are resolved. Native schematic analyzer ran before the driver simulation; its known J107missing-ground and RV1/RV2varistor heuristics remain intentional-contact/false-positive cases. Native ERC/connectivity evidence applies to unchanged CAD and is not an electrical-performance pass. Lifecycle/stock/sourcing and physical tests were outside this simulation task.

## Reproduction

1. Export the saved native schematic with `hardware/tools/export_schematic.py`;run the schematic analyzer.
2. Run `hardware/tools/simulate_system.py` using Windows KiCad Python with numpy/ngspice.
3. Build/run `system_control.cpp` with a C++17 compiler;peripheral stubs are in the source.
4. Run `hardware/tools/report_system_simulation.py` with matplotlib/numpy.

The four `system_*.cir` decks,source/deck hashes,full numerical summaries and plot data are retained beside this report. Plot/report dependencies are listed in `hardware/tools/requirements.txt`;the native CAD remains unchanged. The source of truth remains the native KiCad file; this report generation does not edit it.
'''
    (OUT/'system_report.md').write_text(md)
    integrity={'date':'2026-12-01','schematic_sha256':current,'electrical_cases':total,
               'control_fragment_tests':control['stock_control_fragment_tests'],
               'transient_completion_checked':True,'full_USB_or_RF_emulation':False,
               'physical_qualification':False,'schematic_modified':False,
               'report_pdf_pages':len(pages),'report_paper_mm':[297,210],
               'outputs_sha256':{name:hashlib.sha256((OUT/name).read_bytes()).hexdigest()
                                  for name in ['system_report.md','simulation_report.pdf','system_audio_response.png','system_results.json','system_control.cpp','system_control_results.json','system_reference.json']},
               'regenerable_inputs_sha256':{'system_plot_data.json':hashlib.sha256((OUT/'system_plot_data.json').read_bytes()).hexdigest()}}
    (OUT/'system_receipt.json').write_text(json.dumps(integrity,indent=2)+'\n')
    print(json.dumps({'electrical_cases':total,'control_tests':control['stock_control_fragment_tests'],
                      'A4_landscape_report_pages':len(pages),'PTT_active_max_V':worst_ptt},indent=2))


if __name__=='__main__':main()
