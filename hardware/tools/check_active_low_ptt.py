"""Source-bound active-LOW input analysis; generic models are not qualification."""
import itertools,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
from simulate_circuit import Circuit,ptt_deck,set_params,sha,HW
from ngspice_shared import NgSpice


def main():
    c=Circuit();n=c.n;sim=NgSpice();deck=ptt_deck(c)
    # Critical hardware topology, checked against KiCad's native net export.
    assert n('Q3',3)==n('R110',2)
    assert n('Q3',2)==n('R117',2)==n('R111',1)==n('C111',1)==n('R120',2)
    assert n('Q3',1)==n('R119',1)
    assert n('Q1',2)==n('R119',2)==n('R118',2)
    assert n('Q1',3)==n('J103',1)==n('R117',1)==n('R118',1)
    assert n('Q1',1)==n('J107',4)
    assert n('J107',6)==n('R112',1)==n('R114',1)
    assert n('U1',2)==n('J106',1)==n('J103',2)=='0'
    assert n('JP3',2)==n('R110',1)==n('R120',1)
    assert 'BC557B' in c.values['Q1'] and 'BC547B' in c.values['Q3']
    rows=[];vectors=['i(vusb)','i(vcmd)','i(vled)',f'v({n("J104",2)})',f'v({n("Q3",2)})',f'v({n("Q3",3)})']
    for usb,cmd,temp,beta,corner in itertools.product([4.35,5.25],[0,.6,2.2,3.3,5.25,None],[-40,25,85],[50,200],[-1,1]):
        params=dict(usb=usb,logic=0 if cmd is None else cmd,rcommand=1e12 if cmd is None else .001,bfpc=beta,bfpnp=beta,rbscale=1+.01*corner,rbescale=1-.01*corner,rrefscale=1+.01*corner,rdrivescale=1+.01*corner,battery=3.2)
        d=sim.run(set_params(deck,**params).replace('.temp 25',f'.temp {temp}'),'op',vectors)
        v=[d[x][0] for x in vectors];on=cmd is not None and cmd<=.6
        meets=(v[2]>.008 and v[3]<.4) if on else (abs(v[2])<1e-6 and v[3]>4.9)
        rows.append(dict(USB_V=usb,command_V=cmd,temp_C=temp,generic_beta=beta,resistor_corner=corner,expected='TX' if on else 'OFF',opto_LED_mA=1000*v[2],PTT_V=v[3],input_sink_mA=1000*v[1],PCB_USB_mA=-1000*v[0],reference_V=v[4],Q3_reverse_VBE_V=max(0,v[5]-v[4]),model_meets_criterion=meets))
    # Conservative DC load bound: short Q3 junctions and place Q1 base at USB.
    # This maximizes the available input sink current, independent of generic beta/VBE.
    bounds=[]
    for signs in itertools.product([.99,1.01],repeat=5):
        rt,rb,rd,re,rp=[c.value(ref)*scale for ref,scale in zip(['R117','R111','R119','R110','R120'],signs)]
        gu=1/rt+1/rd;gg=1/rb;gc=1/re+1/rp
        node=(5.25*gu+.6*gc)/(gu+gg+gc)
        bounds.append((node-.6)*gc*1000)
    worst_bound=max(bounds)
    reference_max=5.25*(c.value('R111')*1.01)/(c.value('R117')*.99+c.value('R111')*1.01)
    trans=[]
    scenarios={
      'TX_then_RX':('DC 5','PWL(0 3.3 4.99m 3.3 5m .6 19.99m .6 20m 3.3 30m 3.3)',.001,.001),
      'OFF_with_LOW':('DC 5','DC 0',.001,1e12),
      'startup_idle_HIGH':('PWL(0 0 1m 0 1.01m 5 30m 5)','DC 3.3',.001,.001),
      'startup_open_command':('PWL(0 0 1m 0 1.01m 5 30m 5)','DC 0',1e12,.001),
    }
    for name,(usbsource,cmdsource,rcommand,mode_r) in scenarios.items():
        dck=set_params(deck,rcommand=rcommand,mode_r=mode_r)
        dck=dck.replace(f'VUSB {n("J103",1)} 0 {{usb}}',f'VUSB {n("J103",1)} 0 {usbsource}').replace('VCMD cmd_source 0 {logic}','VCMD cmd_source 0 '+cmdsource)
        vv=['time','i(vled)',f'v({n("J104",2)})']
        d=sim.run(dck,'tran 1u 30m 0 1u',vv)
        def nearest(vec,t):return d[vec][min(range(len(d['time'])),key=lambda i:abs(d['time'][i]-t))]
        trans.append(dict(scenario=name,completed_s=d['time'][-1],peak_opto_LED_mA=max(d['i(vled)'])*1000,PTT_at_10ms_V=nearest(vv[2],.01),PTT_at_25ms_V=nearest(vv[2],.025)))
    currents={}
    measured=['R112','R113','R114','R117','R118','R119','R111','R110']
    for name,logic,mode in [('TX',0,.001),('RX',3.3,.001),('OFF_command_LOW',0,1e12)]:
        vv=['i(vusb)','i(vcmd)','i(vbat)']+[f'v({n(ref,pin)})' for ref in measured for pin in [1,2]]
        data=sim.run(set_params(deck,logic=logic,mode_r=mode),'op',[v for v in vv if v!='v(0)'])
        vals={key:v[0] for key,v in data.items()};vals['v(0)']=0
        currents[name]={'resistor_currents_mA':{ref:1000*(vals[f'v({n(ref,1)})']-vals[f'v({n(ref,2)})'])/c.value(ref) for ref in measured},
                        'USB_PCB_mA':-1000*vals['i(vusb)'],'UART_sink_mA':1000*vals['i(vcmd)'],'battery_mA':-1000*vals['i(vbat)']}
    result={'date':'2026-12-01','schematic_sha256':c.schematic_hash,'netlist_sha256':sha(HW/'checks/netlist.xml'),'model_basis':'Generic NPN/PNP/LED and behavioral optical transfer; not manufacturer models or hardware qualification','DC_cases':rows,'DC_model_criteria':'ON: optical current >8mA and output <0.4V under assumed 5mA PTT load / 10% transfer. OFF: optical current <1uA and output >4.9V. Acceptance bands LOW<=0.6V,HIGH>=2.2V; intermediate band unspecified.','all_DC_model_criteria_met':all(x['model_meets_criterion'] for x in rows),'UART_sink_bound_at_0V6_mA':worst_bound,'sink_bound_basis':'5.25V; all 32 combinations of 1% tolerances; Q3 B/E/C shorted and Q1 base at USB, hence conservative DC available-current bound','FT232_standard_drive_test_current_mA':2,'no_high_drive_required_by_load_bound':worst_bound<2,'unloaded_reference_max_V':reference_max,'transients':trans,'nominal_current_breakdown':currents,'startup_module_behavior_qualified':False,'run_diagnostics':sim.run_diagnostics}
    assert result['all_DC_model_criteria_met']
    assert worst_bound<2 and reference_max<2.2
    assert all(x['peak_opto_LED_mA']<.1 for x in trans if x['scenario']!='TX_then_RX')
    assert trans[0]['PTT_at_10ms_V']<.4 and trans[0]['PTT_at_25ms_V']>4.9
    (HW/'checks/active_low_ptt.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['DC_cases','run_diagnostics']},indent=2))

if __name__=='__main__':main()
