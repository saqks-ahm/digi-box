#!/usr/bin/env python3
"""Check native KiCad exports and compare them with the agreed requirements.

The .kicad_sch is authoritative. This tool writes reports, never schematic data.
Requirements mismatches are reported for review; they never regenerate the CAD.
"""
from pathlib import Path
import hashlib,json,re,sys,xml.etree.ElementTree as ET
sys.dont_write_bytecode=True
from net_connectivity import compare

def main():
    B=Path(__file__).resolve().parents[1];ROOT=B.parent
    schematic=B/'digi_box.kicad_sch'
    requirements=ROOT/'design_evidence/connections/connections.json'
    s=json.loads(requirements.read_text())
    aliases=json.loads((B/'checks/annotation_map.json').read_text())
    parts=[{'ref':aliases.get(p['reference'],p['reference']), 'kind':p['kind'],
            'pins':[{'number':n,'net':net} for n,net in p['pins'].items()]} for p in s['parts']]
    receipt=json.loads((B/'checks/export_receipt.json').read_text())
    assert receipt['source_of_truth']=='hardware/digi_box.kicad_sch'
    assert receipt['schematic_sha256']==hashlib.sha256(schematic.read_bytes()).hexdigest(), 'Export again after editing the schematic'
    for name,expected in receipt['outputs_sha256'].items():
     assert hashlib.sha256((B/name).read_bytes()).hexdigest()==expected, 'Re-export changed output: '+name
    native=ET.parse(B/'checks/netlist.xml')
    actual={(n.get('ref'),n.get('pin')):net.get('name') for net in native.findall('.//nets/net') for n in net.findall('node')}
    expected_refs={p['ref'] for p in parts}
    actual_refs={p.get('ref') for p in native.findall('.//components/comp') if not p.get('ref','').startswith('#')}
    ref_errors={'missing':sorted(expected_refs-actual_refs),'extra':sorted(actual_refs-expected_refs)}
    comparison=compare(parts,actual)
    (B/'checks/netlist_comparison.json').write_text(json.dumps(comparison,indent=2)+'\n')
    erc=json.loads((B/'checks/erc.json').read_text());violations=[v for sheet in erc['sheets'] for v in sheet['violations']]
    raw=schematic.read_text()
    NC=sum(net is None for p in s['parts'] for net in p['pins'].values())
    pdf=(B/'digi_box_schematic.pdf').read_bytes()
    pagecount=len(re.findall(rb'/Type\s*/Page\b',pdf))
    boxes=re.findall(rb'/MediaBox\s*\[([^]]+)\]',pdf)
    assert pagecount==1 and boxes, 'Expect one native PDF page'
    box=[float(x) for x in boxes[0].split()]
    assert abs((box[2]-box[0])*25.4/72-297)<.1 and abs((box[3]-box[1])*25.4/72-210)<.1
    margin=json.loads((B/'checks/page_margins.json').read_text())
    assert margin['passed'] and not margin['violations']
    assert margin['schematic_sha256']==receipt['schematic_sha256']
    report={'date':'2026-12-01','source_of_truth':'hardware/digi_box.kicad_sch',
     'kicad_version':native.findtext('./design/tool',default='Unknown').removeprefix('Eeschema '),
     'sheet':'A4 landscape, 297 x 210 mm','native_PDF_pages':pagecount,
     'requirements_records':len(parts),'connected_terminals_checked':comparison['connected_pins_checked'],
     'intentional_NC':NC,'NC_markers':len(re.findall(r'\(no_connect\b',raw)),
     'native_ERC_violations':len(violations),'requirements_netlist_mismatches':comparison['mismatches'],
     'requirements_component_mismatches':ref_errors,'text_margin_violations':len(margin['violations']),
     'native_export_integrity_passed':True,
     'confidence':'High for native ERC, export integrity, rendered margins and agreement with recorded requirements; not electrical or physical qualification',
     'scope_limits':['Footprints assigned; actual part fit, module voltage/startup and whole USB power budget remain open',
     'Actual selector body mapping, battery connector/polarity, transformer/pot package mapping remain open',
     'PTT sink-current, optical-transfer, audio/USB/RF and prototype operation are not qualified',
     'This check establishes schematic/export consistency only; PCB, SPICE and fabrication evidence are separate'],
     'files':{str(p.relative_to(B)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [schematic,B/'DigiBox.kicad_sym',B/'digi_box_schematic.pdf',B/'checks/netlist.xml',B/'checks/erc.json',B/'checks/page_margins.json',B/'checks/export_receipt.json']}}
    assert not violations
    assert not comparison['mismatches'] and not ref_errors['missing'] and not ref_errors['extra'], 'Review CAD changes against the requirements; the schematic will not be overwritten'
    assert report['NC_markers']==NC
    (B/'checks/summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ['files','scope_limits']},indent=2))

if __name__ == '__main__':
    main()
