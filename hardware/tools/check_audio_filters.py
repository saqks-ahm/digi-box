#!/usr/bin/env python3

def main():
    """Two source-linked ideal filter spot-checks using the existing ngspice library."""
    from pathlib import Path
    import sys,json,math,hashlib
    base=Path(__file__).resolve().parents[1]
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(base/'tools'))
    from ngspice_shared import NgSpice
    from simulate_circuit import Circuit
    c=Circuit();s=NgSpice();cases=[]
    for rr,cs,cc in [('R3','C1','C3'),('R6','C2','C4')]:
        assert c.n(rr,2)==c.n(cs,1) and c.n(cs,2)==c.n(cc,1),(rr,cs,cc,'filter topology mismatch')
        r,v=c.value(rr),c.value(cc);fc=1/(2*math.pi*r*v)
        deck=f'Ideal unloaded local RF filter {rr}/{cc}\nV1 in 0 AC 1\nR1 in mid {r}\nCblock mid out {c.value(cs)}\nCshunt out 0 {v}\nRdc out 0 1G\n.end'
        out=s.run(deck,f'ac lin 3 {fc*.99} {fc*1.01}',['frequency','v(out)'])
        gain=abs(out['v(out)'][1]);db=20*math.log10(gain)
        assert abs(db+3.01029995664)<0.001
        cases.append({'components':[rr,cs,cc],'native_series_shunt_topology_checked':True,'R_ohm':r,'C_F':v,'expected_unloaded_fc_Hz':fc,'bench_DC_return_ohm':1e9,'gain_at_fc_dB':db,'status':'pass','criterion':'At analytical fc, ideal unloaded RC gain is -3.0103 dB within 0.001 dB, retaining the native series DC-block capacitor'})
    report={'date':'2026-12-01','schematic_sha256':c.schematic_hash,'simulator':s.version_log,'cases':cases,'scope':'Ideal unloaded RC spot-check only. Does not qualify RF pickup, full loaded audio or USB/CAT operation. The connected-system study separately models bounded loads.'}
    (base/'checks/audio_filter_simulation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__ == '__main__':
    main()
