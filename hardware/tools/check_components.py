#!/usr/bin/env python3
"""Check all saved component values against the independent specification.

Pinout evidence is explicit per part; generic connectors/purchased-part fit are
not promoted to manufacturer qualification by matching the KiCad files.
"""
from pathlib import Path
import hashlib
import json
import math
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
HW = ROOT/'hardware'


def numeric(value):
    value = value.split()[0]
    try:
        return float(value)
    except ValueError:
        match=re.fullmatch(r'(\d+(?:\.\d+)?)([RrKkMmUuNnPp])(\d*)',value)
        if not match:raise ValueError('Unsupported component value: '+value)
        whole,suffix,fraction=match.groups()
        scales={'R':1,'r':1,'K':1e3,'k':1e3,'M':1e6,'m':1e-3,
                'U':1e-6,'u':1e-6,'N':1e-9,'n':1e-9,'P':1e-12,'p':1e-12}
        return float(whole+('.'+fraction if fraction else ''))*scales[suffix]


def main():
    spec=json.loads((ROOT/'design_evidence/connections/connections.json').read_text())
    aliases=json.loads((HW/'checks/annotation_map.json').read_text())
    tree=ET.parse(HW/'checks/netlist.xml')
    native={c.get('ref'):c for c in tree.findall('./components/comp')}
    pin_names={(n.get('ref'),n.get('pin')):n.get('pinfunction','').split('_')[0]
               for n in tree.findall('./nets/net/node')}
    docs={'Q1':('BC557B_onsemi.pdf',1,'1C/2B/3E; onsemi BC556B/D Rev3'),
          'Q2':('P2N2222A.pdf',1,'1C/2B/3E; onsemi P2N2222A/D Rev7'),
          'Q3':('BC547B_onsemi.pdf',1,'1C/2B/3E; onsemi BC546/D Rev8'),
          'U1':('4N35_Everlight.pdf',1,'1A/2K/3NC/4E/5C/6B; Everlight Rev7')}
    entries=[];values=0
    for part in spec['parts']:
        ref=aliases.get(part['reference'],part['reference']);item=native[ref]
        row=dict(reference=ref,kind=part['kind'],value=item.findtext('value'),
                 footprint=item.findtext('footprint'),pin_count=len(part['pins']),
                 raw_pin_net_coverage='Checked by check_schematic.py against independent specification')
        if part['kind'] in ['resistor','potentiometer','capacitor']:
            expected=part.get('ohm',numeric(part['value']))
            actual=numeric(row['value'])
            assert math.isclose(expected,actual,rel_tol=1e-12), (ref,expected,actual)
            row.update(value_matches_independent_spec=True,value_SI=actual)
            values+=1
        if ref in docs:
            filename,page,basis=docs[ref];path=HW/'datasheets'/filename
            for pin,function in part['pin_functions'].items():
                assert pin_names[ref,pin]==function,(ref,pin,pin_names[ref,pin],function)
            row.update(pinout_status='Manufacturer PDF pinout manually compared with all native numbered terminals',
                       datasheet='hardware/datasheets/'+filename,page=page,basis=basis,
                       datasheet_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),purchased_part_qualified=False)
        elif part['kind']=='transformer':
            row.update(pinout_status='Bourns winding/package reference manually checked; actual fit unqualified',
                       datasheet='hardware/datasheets/LM-NP-1001-B1L.pdf',page=1,
                       basis='1-4 and5-8 separate1:1windings; bottom-view drawing',purchased_part_qualified=False)
        elif part['kind'] in ['connector','jumper','potentiometer']:
            row.update(pinout_status='Raw-file pin/function consistency; purchased connector/pot mapping unqualified',
                       basis='Project harness convention and assigned footprint; exact mating parts still require checking')
        else:
            row.update(pinout_status='Two-terminal non-polar passive; orientation pinout check not applicable',
                       basis='Value checked independently; supplier/rating/package evidence is separate')
        entries.append(row)
    assert len(entries)==55 and values==33
    result=dict(scope='All55component values/pin conventions; manufacturer pinout checks explicitly limited to cited references',
                schematic_sha256=hashlib.sha256((HW/'digi_box.kicad_sch').read_bytes()).hexdigest(),
                components_checked=55,passive_and_pot_values_checked=values,
                manufacturer_semiconductor_pinouts_manually_checked=4,entries=entries,
                physical_qualification_complete=False,engineering_envelopes={'R112_LED_mA_at_4V35_assumed_drops':1000*(4.35-.2-1.5)/(270*1.01),'R112_zero_junction_drop_max_W':5.25**2/(270*.99),'assumptions':'Driverdrop0.2V and LEDdrop1.5V are assumed bounds; this is not a guaranteed composite driver test.'})
    (HW/'checks/component_review.json').write_text(json.dumps(result,indent=2)+'\n')
    print('All55components covered;33passive/pot values match;4specified semiconductor pinouts match native terminals.')


if __name__=='__main__':
    main()
