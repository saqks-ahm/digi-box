"""Connected Digi Box / uBITX v5 electrical study, NOT USB or RF emulation.

Native Digi Box values and pins are read from the checked KiCad XML export.
The radio interface comes from the HF Signals v5 drawing and stock firmware.
Run with Windows KiCad Python (numpy + ngspice). Never changes CAD.
"""
import itertools
import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import numpy as np
from simulate_circuit import Circuit, HW, MODELS, ptt_deck, set_params, sha
from ngspice_shared import NgSpice

OUT = HW / 'checks' / 'simulation'


def body(deck):
    return deck.splitlines()[1:-1]


def transformer(c, ref):
    """Coupled inductors: Bourns minimum L, nominal DCR, typical leakage/loss.

    Nominal small-signal equivalent only. No B-H/core saturation/hysteresis.
    Lshort=Lp*(1-k^2)=14mH; ratio=1. DCR is per winding.
    """
    n = c.n
    return [f'R{ref}p {n(ref,1)} {ref}p {{rdc}}',
            f'R{ref}s {n(ref,5)} {ref}s {{rdc}}',
            f'L{ref}p {ref}p {n(ref,4)} {{lm}}',
            f'L{ref}s {ref}s {n(ref,8)} {{lm*ratio*ratio}}',
            f'K{ref} L{ref}p L{ref}s {{sqrt(1-lleak/lm)}}',
            f'R{ref}loss {ref}p {n(ref,4)} {{rloss}}']


COMMON = ['.param radio=12 lm=2.8 rdc=66 lleak=0.014 rloss=9k ratio=1',
          '.param txpot=0.25 rxpot=1 amp=0.1 rsource=100 micbias=2 rbias=2.2k',
          '.param adcfs=0.1 speakerload=1e12',
          '.param rsens=1e12 rnorm=1m rstrong=1e12 biaslink=1e12',
          '.model RADIO3904 NPN(IS=1e-14 BF=150 VAF=80 CJE=10p CJC=4p TF=0.4n)',
          '.model MUTE7000 NMOS(VTO=2 KP=0.08 LAMBDA=0.02)',
          '.model RADIO_D D(IS=1e-10 N=1.5)',
          '.model RELAY_SW SW(RON=0.1 ROFF=1e12 VT=6 VH=0.1)',
          '.options reltol=1e-4 abstol=1e-12 vntol=1e-7 method=gear maxord=2']


def tx_lines(c, timed=False):
    n = c.n
    if timed:
        sources = ['Bleft dac_l 0 V={(time>0.03 && time<0.11 ? amp*sqrt(2)*sin(2*pi*1500*time) : 0)}',
                   'Bright dac_r 0 V={(time>0.03 && time<0.11 ? amp*sqrt(2)*sin(2*pi*1500*time) : 0)}']
    else:
        sources = ['VL dac_l 0 DC 0 AC 1 SIN(0 {amp*sqrt(2)} 1500)',
                   'VR dac_r 0 DC 0 AC 1 SIN(0 {amp*sqrt(2)} 1500)']
    return [*sources,
            f'RDACL dac_l {n("J101",1)} {{rsource}}',
            f'RDACR dac_r {n("J101",2)} {{rsource}}',
            f'Rtxlow {n("RV1",2)} {n("RV1",1)} {{max(1m,txpot*{c.value("RV1")})}}',
            f'Rtxhigh {n("RV1",3)} {n("RV1",2)} {{max(1m,(1-txpot)*{c.value("RV1")})}}',
            *[c.passive(x) for x in ['C101','C102','R1','R2','R101','R3','C1','C3']],
            *transformer(c, 'T1'),
            '* Actual v5 MIC bias / Q6 network. Modulator AC load remains assumed.',
            'RR66 radio_tx micrail 220', 'CR64 micrail rg 47u',
            f'RR60 micrail {n("J104",1)} 4.7k',
            f'CR60 {n("J104",1)} q6b 1u', 'CR61 q6b rg 1n',
            'RR62 micrail q6b 10k', 'RR61 q6b rg 2.2k',
            'QQ6 q6c q6b q6e RADIO3904', 'RR65 micrail q6c 1k',
            'RR63 q6e q6eb 47', 'RR64 q6eb rg 1k', 'CR62 q6eb rg 47u',
            'CR63 q6c modulator_audio 1u', 'Rmod modulator_audio rg 1k']


def rx_lines(c, timed=False):
    n = c.n
    return ['* Radio detector source/volume and LM386 are bounded behavioral models.',
            'VRX detector rg DC 0 AC 0.05 SIN(0 {amp*sqrt(2)/20} 1500)',
            'RR70 detector volh 1k', 'Rvolhigh volh volm 1m', 'Rvolume volm rg 10k',
            'Rlm_input volm rg 50k', 'CR78 volm rg 1n',
            'RR78 radio_tr mute_gate 100k', 'DD14 radio_tr mute_gate RADIO_D',
            'CR79 mute_gate rg 1u', 'MQ74 volh mute_gate rg rg MUTE7000',
            'RR71 radio12 lm_supply 100', 'CR71 lm_supply rg 47u',
            '* Output swing, output impedance and supply draw are estimates, not TI SPICE.',
            'Blm lm_ideal rg V={max(0.6,min(v(lm_supply,rg)-0.6,v(lm_supply,rg)/2+20*v(volm,rg)))}',
            'Rlm_out lm_ideal lm_out 1',
            'Blm_supply lm_supply rg I={0.004+max(0,i(Vspksense))}',
            'CR74 lm_out spk_after 47u',
            f'Vspksense spk_after {n("J105",1)} 0',
            f'Vspkreturn {n("J105",2)} rg 0',
            f'Rheadphone {n("J105",1)} rg {{speakerload}}',
            'RR76 lm_out zobel_mid 4.7', 'CR75 zobel_mid rg 0.1u',
            *[f'R{ref}_{p} {n(ref,a)} {n(ref,b)} {{{param}}}'
              for ref in ['JP1','JP2']
              for p,a,b,param in [('s',1,2,'rsens'),('n',3,4,'rnorm'),('h',5,6,'rstrong')]],
            *[c.passive(x) for x in ['R4','R15','R9','R16','C103','R5','R6','C2','C4','R144']],
            f'Rbiaslink {n("JP4",1)} {n("JP4",2)} {{biaslink}}',
            f'Rrxlow {n("RV2",2)} {n("RV2",1)} {{max(1m,rxpot*{c.value("RV2")})}}',
            f'Rrxhigh {n("RV2",3)} {n("RV2",2)} {{max(1m,(1-rxpot)*{c.value("RV2")})}}',
            *transformer(c, 'T2'),
            'VMICBIAS card_bias 0 {micbias}',
            f'Rcardbias card_bias {n("J102",1)} {{rbias}}',
            f'Cadc {n("J102",1)} adc_in 1u', 'Radc adc_in adc_ref 50k',
            'VADCREF adc_ref 0 1.65',
            'Badc adc_clipped 0 V={max(-adcfs*sqrt(2),min(adcfs*sqrt(2),v(adc_in,adc_ref)))}']


def tx_deck(c):
    return c.deck('Connected TX: native Digi Box to v5 MIC amplifier', [
        *COMMON, 'VRG rg 0 0', f'VREF {c.n("J104",3)} rg 0',
        'VRADIO radio_tx rg {radio}', *tx_lines(c)])


def rx_deck(c):
    return c.deck('Connected RX: v5 speaker coupling to native Digi Box / assumed USB ADC', [
        *COMMON, 'VRG rg 0 0', 'VRADIO radio12 rg {radio}',
        'VTR radio_tr rg 0', *rx_lines(c)])


def system_deck(c, timed=False, scenario='normal'):
    n = c.n
    original = ptt_deck(c)
    lines = body(original)
    lines = [x for x in lines if not x.startswith(('VLOAD ', 'Rload '))]
    lines = [x.replace('NPN_EST NPN(IS=1e-14 BF=100', 'NPN_EST NPN(IS=1e-14 BF={bf2}') for x in lines]
    lines = [x.replace('BR=5 VAF=75)', 'BR=5 VAF=75 RB=20 CJE=20p CJC=5p TF=1n TR=100n)')
             if x.startswith('.model NPN_EST ') else x for x in lines]
    lines = [x.replace(f'VUSB {n("J103",1)} 0 {{usb}}',
                       f'VUSB host5 0 {{usb}}\nRupstream host5 hub5 {{rup}}\nRuartbranch hub5 {n("J103",1)} {{rbranch}}') for x in lines]
    if timed:
        pulse = 'VCMD cmd_source 0 PWL(0 3.3 19.99m 3.3 20m 0 119.99m 0 120m 3.3 250m 3.3)'
        if scenario == 'port_open_pulse':
            pulse = 'VCMD cmd_source 0 PWL(0 3.3 4.99m 3.3 5m 0 9.99m 0 10m 3.3 250m 3.3)'
        lines = [pulse if x.startswith('VCMD ') else x for x in lines]
        if scenario == 'USB_loss':
            lines = [x.replace('VUSB host5 0 {usb}', 'VUSB host5 0 PWL(0 5 79.99m 5 80m 0 250m 0)') for x in lines]
            # FT232R output assumed to release with its supply: not independent power.
            lines = [x.replace(pulse, 'VCMD cmd_source 0 PWL(0 3.3 19.99m 3.3 20m 0 250m 0)') for x in lines]
        if scenario == 'selector_OFF':
            lines = [x for x in lines if not x.startswith('Rmode ')]
            lines += [f'Spermission {n("J107",4)} {n("J107",6)} permission 0 PERMISSION',
                      'Vpermission permission 0 PWL(0 1 79.99m 1 80m 0 250m 0)',
                      '.model PERMISSION SW(RON=0.001 ROFF=1e12 VT=0.5 VH=0.1)']
    lines += [*COMMON,
              f'.nodeset v({n("J104",2)})=5 v(radio_tr)=0 v(radio_tx)=0 v({n("Q3",2)})=2 v({n("Q1",2)})=5',
              '.param rup=0.4 rbranch=0.3 ihub=0.06 iaudio=0.04 icat=0.03 iuart=0.017 bf2=50 rpull=20k',
              '* Assumed external module loads. The laptop is an electrical source, not a USB host emulator.',
              'Bhub hub5 0 I={ihub*max(0,min(1,v(hub5)/4))}',
              'Baudio hub5 0 I={iaudio*max(0,min(1,v(hub5)/4))}',
              'Bcat hub5 0 I={icat*max(0,min(1,v(hub5)/4))}',
              f'Buart {n("J103",1)} 0 I={{iuart*max(0,min(1,v({n("J103",1)})/4))}}',
              '* Account once for UART output power from its USB-derived linear logic supply.',
              f'Bcmdpower {n("J103",1)} 0 I={{max(0,-i(VCMD))}}',
              f'VRG rg {n("J112",2)} 0', 'VRADIO radio12 rg {radio}',
              f'VMCU mcu5 {n("J104",3)} 5',
              f'Rpull mcu5 {n("J104",2)} {{rpull}}',
              f'Cpttwire {n("J104",2)} rg 1n',
              '* Stock firmware behavioral decision; firmware binary is NOT executed.',
              f'Bfirmware tr_target rg V={{2.5*(1-tanh((v({n("J104",2)},rg)-1.5)/0.02))}}',
              '* Finite bounded GPIO drive prevents ideal-source capacitor impulses.',
              '* 20mA soft current limit / 25ohm small-signal drive are assumptions.',
              'Bgpio rg radio_tr I={0.02*tanh((v(tr_target,radio_tr))/0.5)}',
              'RR150 radio_tr q15b 4.7k', 'CR150 radio_tr rg 0.1u',
              'QQ15 q15c q15b rg RADIO3904',
              '* K1 coil R/L are sensitivity assumptions: no exact relay MPN in PDF.',
              'Rcoil radio12 coil_mid 400', 'Lcoil coil_mid q15c 50m',
              'DD7 q15c radio12 RADIO_D',
              'Brelay relay_control rg V={v(radio12,q15c)}',
              'Srelay radio12 radio_tx relay_control rg RELAY_SW',
              'Rtxoff radio_tx rg 100k', *tx_lines(c, timed), *rx_lines(c, timed)]
    if timed:
        lines = [x.replace('time>0.03 && time<0.11',f'time>0.03 && time<0.11 && v({n("J103",1)})>4') for x in lines]
        lines = [x.replace('VMICBIAS card_bias 0 {micbias}', 'Bcardbias card_bias 0 V={micbias*max(0,min(1,v(hub5)/4))}')
                 .replace('VADCREF adc_ref 0 1.65', 'Bcardref adc_ref 0 V={1.65*max(0,min(1,v(hub5)/4))}') for x in lines]
    return c.deck('Connected Digi Box + uBITX electrical interfaces; bounded models only', lines)


def harmonic(t, y, frequency=1500):
    end = float(t[-1]); start = end - 10/frequency
    sample = np.linspace(start, end, 4000, endpoint=False)
    values = np.interp(sample, t, y)
    columns = [np.ones_like(sample)]
    for h in range(1, 6):
        columns += [np.sin(2*np.pi*frequency*h*sample), np.cos(2*np.pi*frequency*h*sample)]
    beta = np.linalg.lstsq(np.array(columns).T, values, rcond=None)[0]
    peaks = [math.hypot(beta[2*h-1], beta[2*h]) for h in range(1,6)]
    thd = math.sqrt(sum(x*x for x in peaks[1:])) / max(peaks[0], 1e-30)
    return {'fundamental_Vrms': peaks[0]/math.sqrt(2), 'THD_2_to_5_percent': 100*thd,
            'DC_V': float(beta[0]), 'peak_abs_V': float(max(abs(values))),
            'AC_rms_V': float(np.std(values))}


def main():
    c = Circuit(); n = c.n; sim = NgSpice()
    decks = {'system_ptt': system_deck(c), 'system_tx': tx_deck(c), 'system_rx': rx_deck(c)}
    for name, deck in decks.items():
        (OUT/(name+'.cir')).write_text(deck)
    results = {'date':'2026-12-01', 'scope':'Normal active-LOW input; connected electrical interfaces, no laptop USB/software or whole-radio RF emulation',
               'schematic_sha256':c.schematic_hash, 'netlist_sha256':sha(HW/'checks/netlist.xml'),
               'radio_pdf_sha256':sha(HW/'datasheets/uBITX_V5.pdf'),
               'model_status':'info: generic semiconductors and bounded module/firmware models',
               'ptt_DC':[], 'TX_AC':[], 'RX_AC':[], 'TX_transient':[], 'RX_transient':[],
               'system_transient':[], 'USB_budgets':[]}
    data = {'ac':{}, 'waves':{}}
    vectors = [f'v({n("J104",2)})', 'v(radio_tr,rg)', 'v(radio_tx,rg)',
               'i(vusb)', 'i(vcmd)', 'i(vled)', 'i(vbat)', f'v({n("J103",1)})']
    # Real stock Raduino input is much lighter than the prior dummy load.
    # Rpu20k is the strongest manufacturer internal pull-up corner.
    for radio,battery,usb,logic,ctr,temp in itertools.product(
            [12,13.5],[3.2,3.7,4.2],[4.75,5,5.25],[0,.6],[.01,.1],[0,50]):
        params = dict(radio=radio,battery=battery,usb=usb,logic=logic,ctr=ctr)
        deck = set_params(decks['system_ptt'], **params).replace('.temp 25', f'.temp {temp}')
        d = sim.run(deck, 'op', vectors)
        v = [d[x][0] for x in vectors]
        results['ptt_DC'].append({'status':'info', **params, 'temperature_C':temp,
            'PTT_V':v[0], 'Raduino_TR_V':v[1], 'radio_TX_rail_V':v[2],
            'host_total_mA':-1000*v[3], 'UART_source_mA':-1000*v[4],
            'opto_LED_mA':1000*v[5], 'battery_mA':-1000*v[6], 'UART_USB_rail_V':v[7],
            'below_1V5_logic_low':v[0]<1.5})
    # Explicit boundary / failure cases, never hidden as nominal successes.
    exceptions = [('idle_HIGH',{'logic':3.3}),('HIGH_limit',{'logic':2.2}),
                  ('selector_OFF',{'mode_r':1e12}),('battery_zero',{'battery':0}),
                  ('USB_absent',{'usb':0,'logic':0,'ihub':0,'iaudio':0,'icat':0,'iuart':0}),
                  ('very_weak_optical',{'ctr':.001}),('USB_high_stress',{'usb':5.5}),
                  ('idle_5V',{'logic':5}),('disconnected_command',{'rcommand':1e12}),
                  ('delivered_USB_4V35',{'usb':4.35,'rup':0,'rbranch':0,'logic':.6})]
    for name, params in exceptions:
        print('PTT boundary:',name,flush=True)
        d=sim.run(set_params(decks['system_ptt'],**params),'op',vectors)
        v=[d[x][0] for x in vectors]
        results['ptt_DC'].append({'status':'info','case':name,'parameters':params,
            'PTT_V':v[0],'Raduino_TR_V':v[1],'radio_TX_rail_V':v[2],
            'host_total_mA':-1000*v[3],'UART_source_mA':-1000*v[4],
            'opto_LED_mA':1000*v[5],'battery_mA':-1000*v[6],'UART_USB_rail_V':v[7]})
    print('Connected PTT DC cases:',len(results['ptt_DC']),flush=True)

    # Loaded AC paths. Card-side input is deliberately parameterized, not selected hardware.
    for radio,pot,rsource in itertools.product([12,13.5],[.1,.25,.5,1],[32,100,330]):
        params=dict(radio=radio,txpot=pot,rsource=rsource)
        vv=[f'v({n("J104",1)},rg)','v(modulator_audio,rg)']
        d=sim.run(set_params(decks['system_tx'],**params),'ac dec 100 50 10000',['frequency',*vv])
        f=np.real(d['frequency']);mic=np.abs(d[vv[0]]);mod=np.abs(d[vv[1]])
        results['TX_AC'].append({'status':'info',**params,
            'MIC_gain_1500Hz':float(np.interp(1500,f,mic)),
            'modulator_input_gain_1500Hz':float(np.interp(1500,f,mod)),
            'MIC_200_to_3000Hz_delta_dB':float(20*np.log10(np.interp(3000,f,mic)/np.interp(200,f,mic)))})
        if radio==12 and rsource==100:
            data['ac']['TX_pot_'+str(pot)]={'frequency_Hz':f.tolist(),'MIC_V_per_V':mic.tolist(),'modulator_V_per_V':mod.tolist()}
    for radio,pot,range_name,rbias in itertools.product([12,13.5],[.1,.5,1],['SENSITIVE','NORMAL','STRONG'],[2200,10000]):
        params=dict(radio=radio,rxpot=pot,rbias=rbias,
                    rsens=.001 if range_name=='SENSITIVE' else 1e12,
                    rnorm=.001 if range_name=='NORMAL' else 1e12,
                    rstrong=.001 if range_name=='STRONG' else 1e12)
        vv=[f'v({n("J105",1)},rg)','v(adc_in,adc_ref)']
        d=sim.run(set_params(decks['system_rx'],**params),'ac dec 100 50 10000',['frequency',*vv])
        f=np.real(d['frequency']);spk=np.array(d[vv[0]]);adc=np.array(d[vv[1]])
        gain=np.abs(adc/spk)
        results['RX_AC'].append({'status':'info','radio':radio,'rxpot':pot,'range':range_name,'assumed_card_bias_ohm':rbias,
            'SPK_to_ADC_gain_1500Hz':float(np.interp(1500,f,gain)),
            '200_to_3000Hz_delta_dB':float(20*np.log10(np.interp(3000,f,gain)/np.interp(200,f,gain)))})
        if radio==12 and rbias==2200:
            data['ac']['RX_'+range_name+'_pot_'+str(pot)]={'frequency_Hz':f.tolist(),'ADC_per_SPK':gain.tolist()}
    print('Loaded audio AC cases:',len(results['TX_AC'])+len(results['RX_AC']),flush=True)

    for case_index,(radio,pot,amp) in enumerate(itertools.product([12,13.5],[.1,.25,.5,1],[.01,.1,1])):
        vv=[f'v({n("J104",1)},rg)','v(q6c,rg)','v(modulator_audio,rg)',
            f'v({n("T1",1)},{n("T1",4)})','v(micrail,rg)']
        d=sim.run(set_params(decks['system_tx'],radio=radio,txpot=pot,amp=amp),
                  'tran 10u 30m 0 10u',['time',*vv])
        metrics=[harmonic(d['time'],d[v]) for v in vv[:4]]
        results['TX_transient'].append({'status':'info','radio':radio,'txpot':pot,'DAC_each_channel_Vrms':amp,
            'simulation_end_s':d['time'][-1],
            'MIC':metrics[0],'Q6_collector':metrics[1],'modulator':metrics[2],
            'T1_primary':metrics[3],
            'T1_above_600ohm_plus3dBm_voltage_reference':metrics[3]['AC_rms_V']>math.sqrt(.002*600)})
        if radio==12 and amp==1 and pot in [.1,1]:
            take=np.array(d['time'])>.023
            data['waves']['TX_pot_'+str(pot)]={'time_s':np.array(d['time'])[take].tolist(),
                'MIC_V':np.array(d[vv[0]])[take].tolist(),'modulator_V':np.array(d[vv[2]])[take].tolist()}
        if case_index % 6 == 5:
            print('TX transients:',case_index+1,flush=True)
    rx_cases=list(itertools.product([12,13.5],[.1,1],['SENSITIVE','NORMAL','STRONG'],[.001,.1,1,3],[1e12]))
    rx_cases += list(itertools.product([12,13.5],[1],['NORMAL','SENSITIVE'],[1,3],[8,32]))
    for case_index,(radio,pot,range_name,amp,speakerload) in enumerate(rx_cases):
        params=dict(radio=radio,rxpot=pot,amp=amp,speakerload=speakerload,
                    rsens=.001 if range_name=='SENSITIVE' else 1e12,
                    rnorm=.001 if range_name=='NORMAL' else 1e12,
                    rstrong=.001 if range_name=='STRONG' else 1e12)
        vv=[f'v({n("J105",1)},rg)','v(adc_in,adc_ref)',
            f'v({n("T2",1)},{n("T2",4)})','v(lm_supply,rg)']
        d=sim.run(set_params(decks['system_rx'],**params),'tran 10u 30m 0 10u',['time',*vv])
        metrics=[harmonic(d['time'],d[v]) for v in vv[:3]]
        results['RX_transient'].append({'status':'info','radio':radio,'rxpot':pot,'range':range_name,
            'simulation_end_s':d['time'][-1],
            'requested_unloaded_SPK_Vrms':amp,'external_speaker_load_ohm':speakerload,
            'SPK':metrics[0],'ADC':metrics[1],
            'T2_primary':metrics[2],
            'ADC_exceeds_assumed_0V1rms_peak_limit':metrics[1]['peak_abs_V']>.1*math.sqrt(2),
            'ADC_exceeds_assumed_0V5rms_peak_limit':metrics[1]['peak_abs_V']>.5*math.sqrt(2),
            'T2_above_600ohm_plus3dBm_voltage_reference':metrics[2]['AC_rms_V']>math.sqrt(.002*600)})
        if case_index % 12 == 11:
            print('RX transients:',case_index+1,flush=True)
    print('Audio transient cases:',len(results['TX_transient'])+len(results['RX_transient']),flush=True)

    for scenario in ['normal','selector_OFF','USB_loss','port_open_pulse']:
        deck=system_deck(c,True,scenario)
        if scenario=='normal': (OUT/'system_sequence.cir').write_text(deck)
        vv=[f'v({n("J104",2)})','v(cmd_source)','v(radio_tr,rg)','v(radio_tx,rg)',
            f'v({n("J104",1)},rg)',f'v({n("J105",1)},rg)',
            'v(adc_in,adc_ref)', 'i(vusb)','i(vled)', 'v(mute_gate,rg)']
        d=sim.run(deck,'tran 10u 250m 0 10u',['time',*vv])
        # Uniform reduction only for report plots, not metrics.
        t=np.linspace(0,.25,5001)
        reduced={v:np.interp(t,d['time'],d[v]).tolist() for v in vv}
        data['waves']['system_'+scenario]={'time_s':t.tolist(),**reduced}
        sample=lambda name,at:float(np.interp(at,d['time'],d[name]))
        results['system_transient'].append({'status':'info','scenario':scenario,
            'simulation_end_s':d['time'][-1],
            'PTT_at_60ms_V':sample(vv[0],.06),'PTT_at_150ms_V':sample(vv[0],.15),
            'TR_at_60ms_V':sample(vv[2],.06),'TR_at_150ms_V':sample(vv[2],.15),
            'TX_rail_at_60ms_V':sample(vv[3],.06),
            'host_current_peak_mA':float(-1000*min(d['i(vusb)'])),
            'MIC_absolute_peak_V':float(max(abs(np.array(d[vv[4]])))),
            'timing_qualification':False})
    print('Combined transient sequences finished',flush=True)

    # Load budgets are imposed scenarios, not discovered module specifications.
    budgets=[('nominal_assumed',60,40,30,17),('heavy_card_assumed',100,250,100,20),
             ('overload_assumed',100,400,100,20),('suspend_released_assumed',0,.2,.1,.1),
             ('suspend_stuck_LOW_assumed',0,.2,.1,.1)]
    for label,hub,audio,cat,uart in budgets:
        params=dict(ihub=hub/1000,iaudio=audio/1000,icat=cat/1000,iuart=uart/1000,
                    logic=3.3 if label=='suspend_released_assumed' else 0)
        d=sim.run(set_params(decks['system_ptt'],**params),'op',['i(vusb)','i(vcmd)',f'v({n("J103",1)})'])
        host=-1000*d['i(vusb)'][0]
        uartbranch=host-hub-audio-cat
        results['USB_budgets'].append({'status':'info','case':label,
            'assumed_hub_mA':hub,'assumed_soundcard_mA':audio,'assumed_CAT_mA':cat,'assumed_UART_module_mA':uart,
            'host_total_mA':host,'UART_plus_PCB_branch_mA':uartbranch,
            'UART_USB_rail_V':d[f'v({n("J103",1)})'][0],
            'exceeds_configured_USB2_500mA':host>500,
            'soundcard_exceeds_bus_powered_hub_child_100mA':audio>100,
            'UART_function_exceeds_2V5mA_suspend':uartbranch>2.5})
    results['model_limits']=[
        'Real USB enumeration, descriptors, allocation, data integrity, host drivers, FT232 EEPROM and WSJT-X are not executed',
        'Raduino decision is ideal behavior from stock firmware, without execution/polling/50ms debounce and serial timing',
        'GPIO drive is a soft-limited20mA behavioral source; switching times are not MCU/relay specifications',
        'CAT connector mode is contact-graph logic only, not a USB PHY or packet model',
        'RF receiver/mixers/crystals/PA/antenna and actual RF output/decoding are not simulated',
        'BJT/LED/optocoupler models generic; CTR sweep and transistor parameters are not guaranteed manufacturer corners',
        'Transformers use linear nominal loss/leakage and minimum inductance; no core saturation or hysteresis',
        'LM386 bounded gain/swing/power model, relay400ohm/50mH and modulator1kohm are assumptions',
        'Actual USB soundcard levels/noise/gain/clamps and USB hub power topology are unknown',
        'Radio supply is12 or13.5V; radio-side Digi Box bias remains independent3.2–4.2V cell']
    results['run_diagnostics']=sim.run_diagnostics
    results['transient_completion_checked']=True
    results['generator_sha256']=sha(Path(__file__))
    results['simulator_interface_sha256']=sha(HW/'tools/ngspice_shared.py')
    results['deck_sha256']={name:sha(OUT/(name+'.cir')) for name in [*decks,'system_sequence']}
    assert c.schematic_hash==sha(HW/'digi_box.kicad_sch')
    results['schematic_modified']=False
    (OUT/'system_results.json').write_text(json.dumps(results,indent=2)+'\n')
    (OUT/'system_plot_data.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
    print(json.dumps({k:len(results[k]) for k in ['ptt_DC','TX_AC','RX_AC','TX_transient','RX_transient','system_transient','USB_budgets']},indent=2))


if __name__=='__main__':
    main()
