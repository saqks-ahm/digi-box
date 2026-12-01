"""Source-linked, initial Digi Box simulations; never modifies the schematic.

Run with Windows KiCad Python, or Python with libngspice installed on Linux.
Outputs deliberately distinguish ideal-passive checks from generic-model results.
"""
import csv
import hashlib
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.dont_write_bytecode = True
from ngspice_shared import NgSpice

HW = Path(__file__).resolve().parents[1]
OUT = HW / "checks" / "simulation"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Circuit:
    def __init__(self):
        self.schematic_hash = sha(HW / "digi_box.kicad_sch")
        receipt = json.loads((HW / "checks" / "export_receipt.json").read_text())
        assert self.schematic_hash == receipt["schematic_sha256"], "Export the saved schematic first"
        assert sha(HW / "checks" / "netlist.xml") == receipt["outputs_sha256"]["checks/netlist.xml"]
        root = ET.parse(HW / "checks" / "netlist.xml").getroot()
        self.values = {x.attrib["ref"]: x.findtext("value")
                       for x in root.findall("./components/comp")}
        self.pins = {}
        self.net_names = {}
        for index, net in enumerate(root.findall("./nets/net")):
            node = "0" if net.attrib["name"] == "GND_PC" else "n" + str(index)
            self.net_names[node] = net.attrib["name"]
            for pin in net:
                self.pins[(pin.attrib["ref"], pin.attrib["pin"])] = node

    def n(self, ref, pin):
        return self.pins[(ref, str(pin))]

    def value(self, ref):
        value = self.values[ref].split()[0]
        # KiCad value strings include embedded multipliers: 2u2, 4k7, 100R.
        match = re.fullmatch(r"(\d+)([RrKkMmUuNnPp])(\d*)", value)
        if match:
            a, suffix, b = match.groups()
            scales = {"r": 1, "k": 1e3, "m": 1e-3, "u": 1e-6,
                      "n": 1e-9, "p": 1e-12}
            return float(a + ("." + b if b else "")) * (1e6 if suffix == "M" else scales[suffix.lower()])
        return float(value)

    def passive(self, ref):
        return f"{ref} {self.n(ref, 1)} {self.n(ref, 2)} {self.value(ref):.12g}"

    def transformer(self, ref):
        # Lossless 1:1 voltage relation AND reflected current, not a one-way buffer.
        return [f"E{ref} {self.n(ref, 5)} {self.n(ref, 8)} {self.n(ref, 1)} {self.n(ref, 4)} 1",
                f"F{ref} {self.n(ref, 1)} {self.n(ref, 4)} E{ref} -1"]

    def deck(self, title, lines):
        names = [f"* {key} = {value}" for key, value in self.net_names.items()]
        return "\n".join([title, "* From native KiCad XML; source SHA256 " + self.schematic_hash,
                          *names, *lines, ".end", ""])


MODELS = [
    "* Illustrative equation models, NOT manufacturer SPICE models or guaranteed limits.",
    ".model NPN_EST NPN(IS=1e-14 BF=100 BR=5 VAF=75)",
    ".model IR_EST D(IS=9e-13 N=2 RS=2)",
    ".model RED_EST D(IS=1e-19 N=2)",
    ".model GREEN_EST D(IS=1e-20 N=2)",
]


def ptt_deck(c):
    n = c.n
    return c.deck("Digi Box normal active-LOW PTT: generic-model sensitivity only", [
        ".param usb=5 logic=0 battery=3.7 ctr=0.1 rload=1k mode_r=1m rcommand=1m rbscale=1 rbescale=1 rrefscale=1 rdrivescale=1 bfpc=200 bfpnp=180", ".temp 25",
        *MODELS,
        f"VUSB {n('J103',1)} 0 {{usb}}",
        "VCMD cmd_source 0 {logic}",
        f"Rcommand cmd_source {n('JP3',2)} {{rcommand}}",
        # Zero-volt reference is a simulator reference, not a physical ground join.
        f"VREF {n('J112',2)} 0 0",
        f"VBAT {n('J112',1)} {n('J112',2)} {{battery}}",
        *[c.passive(r) for r in ['R112','R113','R114','R115','R116','R118','R120','C110','C111']],
        f"R110 {n('R110',1)} {n('R110',2)} {{{c.value('R110')}*rbscale}}",
        f"R111 {n('R111',1)} {n('R111',2)} {{{c.value('R111')}*rbescale}}",
        f"R117 {n('R117',1)} {n('R117',2)} {{{c.value('R117')}*rrefscale}}",
        f"R119 {n('R119',1)} {n('R119',2)} {{{c.value('R119')}*rdrivescale}}",
        '.model PC_NPN NPN(IS=1e-14 BF={bfpc} BR=5 VAF=60 CJE=10p CJC=4p TF=1n TR=100n)',
        '.model PC_PNP PNP(IS=1e-14 BF={bfpnp} BR=5 VAF=60 CJE=10p CJC=4p TF=1n TR=100n)',
        f"Q1 {n('Q1',1)} {n('Q1',2)} {n('Q1',3)} PC_PNP",
        f"Q3 {n('Q3',1)} {n('Q3',2)} {n('Q3',3)} PC_NPN",
        f"Q2 {n('Q2',1)} {n('Q2',2)} {n('Q2',3)} NPN_EST",
        f"Rmode {n('J107',4)} {n('J107',6)} {{mode_r}}",
        f"Dopto {n('U1',1)} led_sense IR_EST",
        f"VLED led_sense {n('U1',2)} 0",
        f"Dred {n('J106',3)} {n('J106',1)} RED_EST",
        f"Dgreen {n('J106',2)} {n('J106',1)} GREEN_EST",
        "* CTR is a chosen sensitivity parameter, not a 4N35 rating at this voltage.",
        "* Simple compliance factor falls to zero at VCE=0; no storage/temperature model.",
        f"Bphoto {n('U1',5)} {n('U1',4)} I={{ctr*max(0,i(VLED))*max(0,min(1,v({n('U1',5)},{n('U1',4)})/0.2))}}",
        f"Ropto_dark {n('U1',5)} {n('U1',4)} 1e12",
        f"VLOAD load_hi {n('J104',3)} 5",
        f"Rload load_hi {n('J104',2)} {{rload}}",
    ])


def tx_deck(c):
    n=c.n
    return c.deck("Digi Box TX audio: ideal 1:1 transformer and assumed external loads", [
        ".param pot=1 rsource=100 rmic=2.2k right=1",
        "* Both channels in phase by default; AC amplitudes are normalization, not recommended drive.",
        "VL left_source 0 DC 0 AC 1", "VR right_source 0 DC 0 AC {right}",
        f"RsourceL left_source {n('J101',1)} {{rsource}}",
        f"RsourceR right_source {n('J101',2)} {{rsource}}",
        f"RpotL {n('RV1',2)} {n('RV1',1)} {{max(1m,min({c.value('RV1')-0.001},pot*{c.value('RV1')}))}}",
        f"RpotH {n('RV1',3)} {n('RV1',2)} {{max(1m,min({c.value('RV1')-0.001},(1-pot)*{c.value('RV1')}))}}",
        *[c.passive(x) for x in ['C101','C102','R1','R2','R101','R3','C1','C3']],
        *c.transformer('T1'),
        f"VREF {n('J104',3)} 0 0",
        f"Rmic {n('J104',1)} {n('J104',3)} {{rmic}}",
    ])


def rx_deck(c):
    n=c.n
    return c.deck("Digi Box RX audio: floating input, ideal transformer and assumed MIC load", [
        ".param pot=1 rsource=8 rmic=2.2k range_sensitive=1e12 range_normal=1m range_strong=1e12",
        "VSPK speaker_source speaker_return DC 0 AC 1",
        # Reference only; neither speaker lead is connected to radio ground in hardware.
        "Rnumeric_ref speaker_return 0 1e12",
        f"Rsource speaker_source {n('J105',1)} {{rsource}}",
        f"Vreturn {n('J105',2)} speaker_return 0",
        *[f"R{ref}_{pos} {n(ref,a)} {n(ref,b)} {{{param}}}"
          for ref in ['JP1','JP2']
          for pos,a,b,param in [('s',1,2,'range_sensitive'),('n',3,4,'range_normal'),('h',5,6,'range_strong')]],
        *[c.passive(x) for x in ['R4','R15','R9','R16','C103','R5','R6','C2','C4','R144']],
        f"RJP4 {n('JP4',1)} {n('JP4',2)} 1e12",
        f"RpotL {n('RV2',2)} {n('RV2',1)} {{max(1m,min({c.value('RV2')-0.001},pot*{c.value('RV2')}))}}",
        f"RpotH {n('RV2',3)} {n('RV2',2)} {{max(1m,min({c.value('RV2')-0.001},(1-pot)*{c.value('RV2')}))}}",
        *c.transformer('T2'),
        f"Rmic {n('J102',1)} 0 {{rmic}}",
    ])


def set_params(deck, **params):
    return deck.replace(".end\n", ".param " + " ".join(f"{k}={v}" for k,v in params.items()) + "\n.end\n")


def db(value):
    return 20 * math.log10(max(abs(value), 1e-30))


def interpolate(xs, ys, x):
    for i in range(1,len(xs)):
        if xs[i] >= x:
            t=(math.log(x)-math.log(xs[i-1]))/(math.log(xs[i])-math.log(xs[i-1]))
            return ys[i-1] + t*(ys[i]-ys[i-1])
    return ys[-1]


def main():
    c=Circuit()
    OUT.mkdir(exist_ok=True, parents=True)
    sim=NgSpice()
    decks={"ptt":ptt_deck(c), "tx_audio":tx_deck(c), "rx_audio":rx_deck(c)}
    rc=c.deck("Isolated nominal 100 ohm + 1 nF low pass: analytical sanity check", [
        "Vtest in 0 DC 0 AC 1", f"Rtest in out {c.value('R3')}",
        f"Ctest out 0 {c.value('C3')}",
        "* C1, transformer, source, load and pot intentionally excluded from THIS check only.",
    ])
    decks['isolated_rc']=rc
    for name,deck in decks.items():
        (OUT/(name+'.cir')).write_text(deck,encoding='utf-8')
    results={"schematic_sha256":c.schematic_hash,"netlist_sha256":sha(HW/'checks'/'netlist.xml'),
             "simulator_library":sim.library,"simulator_version":sim.version_log,
             "model_basis":"Ideal passives/transformers; generic BJT/LED equations and behavioral CTR. Not manufacturer simulation models.",
             "defaults":{"ptt":{"USB_V":5,"logic_V":0,"polarity":"normal active-LOW","battery_V":3.7,"CTR_ratio":0.1,"external_pullup_V":5,"external_pullup_ohms":1000,"mode":"PTT","temperature_C":25},
                         "tx":{"source_ohms_each_channel":100,"left_AC_V":1,"right_AC_V":1,"channels_in_phase":True},
                         "rx":{"differential_source_AC_V":1,"differential_source_ohms":8,"JP4":"open"}},
             "ptt_cases":[],"audio_cases":[]}
    vectors=['i(vusb)','i(vcmd)','i(vled)','i(vbat)',
             f"v({c.n('J104',2)})",f"v({c.n('R113',2)})",f"v({c.n('R114',2)})",
             f"v({c.n('R114',1)})"]
    cases=[('asserted_LOW',{}),('asserted_LOW_limit',{'logic':0.6}),
           ('idle_HIGH_3V3',{'logic':3.3}),('idle_HIGH_limit',{'logic':2.2}),
           ('mode_OFF_asserted',{'logic':0,'mode_r':1e12}),
           ('command_disconnected',{'logic':5,'rcommand':1e12}),
           ('reset_weak_pullup_assumed_200k',{'logic':5,'rcommand':200000}),
           ('battery_forced_zero_volts',{'battery':0}),
           ('USB_low_asserted',{'usb':4.35,'logic':0.6}),
           ('idle_HIGH_5V_IO',{'usb':5.25,'logic':5}),
           ('USB_5V25_asserted',{'usb':5.25,'logic':0}),
           ('USB_5V5_stress_only',{'usb':5.5,'logic':0})]
    cases += [(f'battery_{bat}_CTR_{ctr}_load_{int(5000/rload)}mA',
               {'battery':bat,'ctr':ctr,'rload':rload})
              for bat in [3.2,3.7,4.2] for ctr in [0.01,0.03,0.1,1] for rload in [1000,250]]
    # Sensitivity only: generic transistor, resistor tolerances and temperature.
    cases += [(f'logic_{logic}_USB_{usb}_temp_{temp}_tolerance',
               {'logic':logic,'usb':usb,'temperature':temp,'rbscale':1.01,'rbescale':0.99,'rrefscale':1.01,'rdrivescale':1.01,'bfpc':100,'bfpnp':100})
              for logic in [0.6,2.2,3.2] for usb in [4.35,5.25] for temp in [-40,25,85]]
    for name,params in cases:
        deck=set_params(decks['ptt'],**{k:v for k,v in params.items() if k!='temperature'})
        deck=deck.replace('.temp 25',f".temp {params.get('temperature',25)}")
        data=sim.run(deck,'op',vectors)
        get=lambda v: data[v][0]
        vusb=params.get('usb',5)
        vout=get(vectors[4])
        results['ptt_cases'].append({
            'case':name,'status':'info','parameters':params,
            'usb_current_mA':-1000*get('i(vusb)'),
            'uart_source_mA':-1000*get('i(vcmd)'),
            'PCB_plus_UART_output_current_mA':-1000*(get('i(vusb)')+get('i(vcmd)')),
            'opto_led_mA':1000*get('i(vled)'),
            'green_led_mA':1000*(vusb-get(vectors[5]))/c.value('R113'),
            'red_led_mA':1000*(get(vectors[7])-get(vectors[6]))/c.value('R114'),
            'battery_current_mA':-1000*get('i(vbat)'),
            'ptt_voltage_V':vout,'ptt_sink_mA':1000*(5-vout)/params.get('rload',1000),
        })
    curves={}
    for direction in ['tx','rx']:
        output=c.n('J104',1) if direction=='tx' else c.n('J102',1)
        ranges=['TX'] if direction=='tx' else ['SENSITIVE','NORMAL','STRONG']
        for load in [2200,10000]:
            for pot in [0.5,1]:
                for range_name in ranges:
                    params={'pot':pot,'rmic':load}
                    if direction=='rx':
                        params.update({f'range_{r.lower()}':0.001 if r==range_name else 1e12
                                       for r in ranges})
                    data=sim.run(set_params(decks[direction+'_audio'],**params),
                                 'ac dec 100 10 10Meg',['frequency',f'v({output})'])
                    f=[v.real if isinstance(v,complex) else v for v in data['frequency']]
                    voltage=data[f'v({output})']
                    gain=[db(v) for v in voltage]
                    name=f'{direction}_{range_name}_pot{int(pot*100)}_load{load}'
                    if load==2200: curves[name]=gain
                    entry={'case':name,'status':'info','input_V_AC':1,'assumed_load_ohms':load,
                           'pot_fraction':pot,'range':range_name,
                           'gain_dB':{str(hz):interpolate(f,gain,hz) for hz in [200,500,1500,2500,3000]},
                           'notes':'Lossless 1:1 transformer. External impedances assumed, not selected module measurements.'}
                    entry['gain_V_per_V_1500Hz']=10**(entry['gain_dB']['1500']/20)
                    results['audio_cases'].append(entry)
    data=sim.run(rc,'ac dec 1000 100k 10Meg',['frequency','v(out)'])
    fs=[x.real if isinstance(x,complex) else x for x in data['frequency']]
    gains=[db(x) for x in data['v(out)']]
    target=-10*math.log10(2)
    cutoff=None
    for i in range(1,len(fs)):
        if gains[i]<=target<gains[i-1]:
            t=(target-gains[i-1])/(gains[i]-gains[i-1])
            cutoff=math.exp(math.log(fs[i-1])+t*(math.log(fs[i])-math.log(fs[i-1])))
            break
    expected=1/(2*math.pi*c.value('R3')*c.value('C3'))
    assert cutoff is not None
    error=100*abs(cutoff/expected-1)
    results['isolated_rc']={'status':'pass' if error<0.1 else 'fail',
        'expected_fc_Hz':expected,'simulated_fc_Hz':cutoff,'error_percent':error,
        'criterion':'Nominal isolated R3/C3 and equal-valued R6/C4, cutoff error <0.1%. Not full circuit/RF validation.'}
    with (OUT/'audio_response.csv').open('w',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(['frequency_Hz',*[name+'_dB' for name in curves]])
        for i,hz in enumerate(f):writer.writerow([hz,*[curve[i] for curve in curves.values()]])
    assert sha(HW/'digi_box.kicad_sch')==c.schematic_hash,'Schematic changed during simulation'
    results['schematic_modified']=False
    results['run_diagnostics']=sim.run_diagnostics
    results['deck_sha256']={name+'.cir':sha(OUT/(name+'.cir')) for name in decks}
    (OUT/'results.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'simulator':'ngspice-46 (KiCad shared library)',
                      'ptt_cases':len(cases),'audio_cases':len(results['audio_cases']),
                      'isolated_rc':results['isolated_rc'],'schematic_modified':False},indent=2))


if __name__=='__main__':main()
