#!/usr/bin/env python3
"""Portable integrity audit of the owned project; never imports CAD or changes it."""
import argparse
import ast
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
HARDWARE = ROOT/'hardware'
SKIP = {'.agents','.git','.codex','.aws','.venv','__pycache__','dist','build'}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=HARDWARE/'checks/project_integrity.json')
    args = parser.parse_args()
    files = [p for p in ROOT.rglob('*') if p.is_file() and p.resolve()!=args.output.resolve() and not any(v in SKIP for v in p.relative_to(ROOT).parts)]
    errors=[];local_state=[];links=syntax=0;jsonfiles=0
    for path in files:
        if path.suffix=='.json':
            jsonfiles+=1
            try:json.loads(path.read_text(encoding='utf-8'))
            except (ValueError,UnicodeError) as e:errors.append(f'Invalid JSON: {path.relative_to(ROOT)}: {e}')
        elif path.suffix=='.py':
            syntax+=1
            try:ast.parse(path.read_text(encoding='utf-8'),filename=str(path))
            except (SyntaxError,UnicodeError) as e:errors.append(f'Invalid Python: {path.relative_to(ROOT)}: {e}')
        elif path.suffix=='.md':
            text=path.read_text(encoding='utf-8')
            for href in re.findall(r'!?\[[^\]]*\]\(([^\n)]+)\)',text):
                href=href.strip().strip('<>')
                if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:',href) or href.startswith('#'):continue
                name=unquote(href.split('#')[0])
                if not name:continue
                links+=1
                if (path.parent/name).resolve()==args.output.resolve():continue
                if not (path.parent/name).is_file() and not (path.parent/name).is_dir():
                    errors.append(f'Broken link: {path.relative_to(ROOT)} -> {href}')
    manifest=json.loads((ROOT/'manifest.json').read_text())
    for name,expected in manifest['source_sha256'].items():
        if digest(HARDWARE/name)!=expected:errors.append('CAD differs from reviewed manifest: '+name)
    for variant in manifest.get('assembly_variants',{}).values():
        if not variant.get('verification'):continue
        record=variant['verification'];base=ROOT/variant['directory']
        data=json.loads((ROOT/record).read_text())
        for key in ['source_sha256','outputs_sha256']:
            for name,expected in data[key].items():
                p=base/name
                if not p.is_file() or digest(p)!=expected:
                    errors.append(f'Stale/missing variant artifact: {record} -> {name}')
        reference = ROOT/data.get('reference_schematic_path','hardware/digi_box.kicad_sch')
        if data['reference_schematic_sha256']!=digest(reference):
            errors.append('Variant circuit comparison is stale: '+record)
        native=json.loads((base/'checks/drc.json').read_text())
        if any(native[k] for k in ['violations','unconnected_items','schematic_parity']):
            errors.append('Native variant PCB check has findings: '+record)
    bindings=[('hardware/checks/pot_header_3d.json',ROOT,'model_files_sha256'),
              ('hardware/checks/export_receipt.json',HARDWARE,'outputs_sha256'),
              ('hardware/checks/summary.json',HARDWARE,'files'),
              ('hardware/checks/simulation/system_receipt.json',HARDWARE/'checks/simulation','outputs_sha256'),
              ('hardware/checks/lioncircuits_assembly.json',ROOT,'outputs_sha256')]
    for record,base,key in bindings:
        data=json.loads((ROOT/record).read_text())
        for name,expected in data[key].items():
            p=base/name
            if not p.is_file() or digest(p)!=expected:errors.append(f'Stale/missing bound output: {record} -> {name}')
        for name,expected in data.get('inputs_sha256',{}).items():
            p=ROOT/name
            if not p.is_file() or digest(p)!=expected:
                errors.append(f'Stale/missing assembly input: {record} -> {name}')
        for name,expected in data.get('regenerable_inputs_sha256',{}).items():
            p=base/name
            if p.exists() and (not p.is_file() or digest(p)!=expected):
                errors.append(f'Stale local intermediate: {record} -> {name}')
    for record in ['hardware/checks/pcb_routing.json','hardware/checks/mechanical_fit.json','hardware/checks/pcb_geometry.json']:
        data=json.loads((ROOT/record).read_text())
        if data['source_sha256']!=manifest['source_sha256']:errors.append('Stale native audit: '+record)
    receipt=json.loads((HARDWARE/'checks/pcb_routing_receipt.json').read_text())
    for name,expected in receipt['artifacts_sha256'].items():
        p=ROOT/name
        if not p.is_file() or digest(p)!=expected:errors.append('Stale routing binding: '+name)
    for name,expected in receipt.get('local_artifacts_sha256',{}).items():
        p=ROOT/name
        if p.exists() and (not p.is_file() or digest(p)!=expected):
            errors.append('Stale local routing intermediate: '+name)
    for path in [HARDWARE/'digi_box_schematic.pdf',HARDWARE/'digi_box_pcb_layout.pdf',HARDWARE/'checks/simulation/simulation_report.pdf']:
        if not path.is_file():errors.append('Missing drawing: '+str(path.relative_to(ROOT)))
    for path in files:
        if path.suffix in ['.kicad_prl','.pyc','.bak','.lck']:local_state.append(str(path.relative_to(ROOT)))
        if path.suffix=='.pdf' and 'datasheets' not in path.parts and re.search(r'[_-]A[34](?:[_.-]|$)',path.name):
            errors.append('Page size in generated filename: '+str(path.relative_to(ROOT)))
    groups=defaultdict(list)
    for path in files:
        if path.resolve()!=args.output.resolve() and path.suffix not in ['.kicad_prl','.pyc','.bak','.lck']:
            groups[digest(path)].append(str(path.relative_to(ROOT)))
    duplicate=[v for v in groups.values() if len(v)>1]
    if duplicate:errors.append('Exact duplicate files: '+json.dumps(duplicate))
    drc=json.loads((HARDWARE/'checks/pcb_routing_drc.json').read_text())
    for key in ['violations','unconnected_items','schematic_parity']:
        if drc[key]:errors.append('Native PCB check has findings: '+key)
    report=dict(scope='Repository integrity and retained native evidence; not electrical/fabrication qualification',
                file_count=len(files),local_editor_state_files=local_state,json_files_parsed=jsonfiles,python_files_parsed=syntax,
                local_markdown_links_checked=links,exact_duplicates=duplicate,errors=errors,
                passed=not errors,CAD_modified=False)
    args.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
    return 1 if errors else 0


if __name__=='__main__':
    raise SystemExit(main())
