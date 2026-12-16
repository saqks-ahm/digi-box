#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Package one reviewed PCB variant for GitHub Releases without editing CAD."""
import argparse
from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[2]
VARIANTS = {
    'v1.0-mixed': {'key':'mixed','title':'Digi Box v1.0 — mixed assembly','directory':'hardware','base':'digi_box','gerbers':'digi_box_v1.0_gerbers.zip','bom':'digi_box_v1.0_mixed_bom.csv','positions':55,'size':[100,80]},
    'v1.0-through-hole': {'key':'through_hole','title':'Digi Box v1.0 — through-hole','directory':'hardware/through_hole','base':'digi_box_tht','gerbers':'digi_box_v1.0_through_hole_gerbers.zip','bom':'digi_box_v1.0_through_hole_bom.csv','positions':55,'size':[120,90]},
    'v1.1-minimal-through-hole': {'key':'minimal_through_hole','title':'Digi Box v1.1 — minimal through-hole','directory':'hardware/minimal_through_hole','base':'digi_box_minimal_tht','gerbers':'digi_box_v1.1_minimal_through_hole_gerbers.zip','bom':'digi_box_v1.1_minimal_through_hole_bom.csv','positions':47,'size':[120,90]},
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def natural_key(ref):
    import re
    return [(int(s) if s.isdigit() else s) for s in re.split(r'(\d+)',ref)]


def make_bom(netlist, output, expected):
    groups = defaultdict(list)
    references = set()
    for comp in ET.parse(netlist).getroot().findall('components/comp'):
        ref = comp.attrib['ref']
        if ref in references:
            raise ValueError('Duplicate component: '+ref)
        references.add(ref)
        fields = {f.attrib['name']:(f.text or '') for f in comp.findall('fields/field')}
        row = (comp.findtext('value',''),comp.findtext('footprint',''),fields.get('MPN',''),
               fields.get('Manufacturer',''),comp.findtext('datasheet',''),fields.get('BOM Comments','').strip(' ;'))
        groups[row].append(ref)
    if len(references)!=expected:
        raise ValueError(f'Expected {expected} component positions; found {len(references)}')
    with output.open('w',encoding='utf-8',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['References','Quantity','Value','Footprint','MPN','Manufacturer','Datasheet','Notes'])
        for row,refs in sorted(groups.items(),key=lambda item:natural_key(sorted(item[1],key=natural_key)[0])):
            writer.writerow([','.join(sorted(refs,key=natural_key)),len(refs),*row])
    return len(references)


def package(tag, output):
    config = VARIANTS[tag]
    folder = ROOT/config['directory']
    base = config['base']
    project = json.loads((ROOT/'manifest.json').read_text())
    variant = project['assembly_variants'][config['key']]
    if config['key']=='mixed':
        bindings = project['source_sha256']
        drc = ROOT/'hardware/checks/pcb_routing_drc.json'
    else:
        bindings = json.loads((ROOT/variant['verification']).read_text())['source_sha256']
        drc = folder/'checks/drc.json'
    for name,expected in bindings.items():
        if digest(folder/name)!=expected:
            raise ValueError('CAD differs from reviewed source: '+str(folder/name))
    report = json.loads(drc.read_text())
    if any(report[key] for key in ['violations','unconnected_items','schematic_parity']):
        raise ValueError('Native PCB check has unresolved findings')
    erc = json.loads((folder/'checks/erc.json').read_text())
    if any(sheet['violations'] for sheet in erc['sheets']):
        raise ValueError('Native schematic ERC has unresolved findings')
    gerber = folder/config['gerbers']
    with zipfile.ZipFile(gerber) as archive:
        if archive.testzip() is not None:
            raise ValueError('Corrupt manufacturing archive')
        names = archive.namelist()
        if len(names)!=10 or not any(n.endswith('-PTH.drl') for n in names) or not any(n.endswith('-NPTH.drl') for n in names):
            raise ValueError('Unexpected Gerber/drill package contents')
    selected = [gerber,folder/(base+'_schematic.pdf'),folder/(base+'_pcb_layout.pdf')]
    expected_names = {p.name for p in selected}|{config['bom'],'release_manifest.json','SHA256SUMS.txt'}
    output = output.resolve()
    if output==ROOT or output==folder.resolve() or any(p.resolve()==output for p in selected):
        raise ValueError('Use a separate build directory')
    output.mkdir(parents=True,exist_ok=True)
    extras = [p.name for p in output.iterdir() if p.name not in expected_names]
    if extras:
        raise ValueError('Output directory contains unrelated files: '+', '.join(extras))
    for source in selected:
        shutil.copyfile(source,output/source.name)
    make_bom(folder/'checks/netlist.xml',output/config['bom'],config['positions'])
    commit = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    data = {
        'tag':tag,'title':config['title'],'classification':'prototype prerelease',
        'source_commit':commit,'board_mm':config['size'],'board_component_positions':config['positions'],
        'source_project':str((folder/(base+'.kicad_pro')).relative_to(ROOT)),
        'source_sha256':{str((folder/name).relative_to(ROOT)):digest(folder/name) for name in bindings},
        'files_sha256':{p.name:digest(p) for p in sorted(output.iterdir()) if p.name not in ['release_manifest.json','SHA256SUMS.txt']},
        'editable_source':'GitHub Source code (zip) at this release tag; keep shared library directories intact',
        'BOM_scope':'Main-PCB component positions only; excludes off-board modules, battery, cables, panel hardware and mounting screws. Blank MPNs remain unspecified; no live sourcing validation.',
        'manufacturing_files_regenerated':False,'physical_qualification_complete':False,
        'native_PCB_check_counts':{key:len(report[key]) for key in ['violations','unconnected_items','schematic_parity']},
    }
    (output/'release_manifest.json').write_text(json.dumps(data,indent=2)+'\n')
    files = sorted(p for p in output.iterdir() if p.name!='SHA256SUMS.txt')
    (output/'SHA256SUMS.txt').write_text(''.join(digest(p)+'  '+p.name+'\n' for p in files))
    print(json.dumps({'tag':tag,'output':str(output),'assets':sorted(expected_names),'source_commit':commit},indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tag',required=True,choices=VARIANTS)
    parser.add_argument('--output-dir',type=Path,default=ROOT/'dist')
    args = parser.parse_args()
    package(args.tag,args.output_dir)


if __name__=='__main__':
    main()
