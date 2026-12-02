#!/usr/bin/env python3
"""Fill the supplied LionCircuits XLSX templates for mixed-board SMT-only assembly.

Uses the Python standard library and native KiCad CLI. No CAD writes, part
substitutions, live sourcing, panelization or through-hole factory assembly.
"""
import argparse
from collections import defaultdict
from copy import deepcopy
import csv
from datetime import datetime, timezone
import io
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

sys.dont_write_bytecode = True
from project_paths import ROOT, HARDWARE, CHECKS, PCB, PROJECT, SCHEMATIC, find_kicad_cli, native_path, sha256

NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
ET.register_namespace('x', NS)
ET.register_namespace('r', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships')


def tag(name):
    return '{'+NS+'}'+name


def natural(ref):
    return [int(s) if s.isdigit() else s for s in re.split(r'(\d+)', ref)]


def cell_value(cell):
    if cell.get('t') == 'inlineStr':
        return ''.join(cell.itertext())
    return cell.findtext(tag('v'), default='')


def put_cell(row, address, value, style):
    cell = ET.SubElement(row, tag('c'), r=address, s=str(style))
    if isinstance(value, (int, float)):
        assert math.isfinite(value)
        ET.SubElement(cell, tag('v')).text = format(value, '.12g')
    else:
        cell.set('t', 'inlineStr')
        ET.SubElement(ET.SubElement(cell, tag('is')), tag('t')).text = str(value)
    return cell


def write_book(template, output, headers, rows, title, subtitle, notes, widths):
    """Preserve the original workbook, guidelines, columns and named upload sheet."""
    with ZipFile(template) as src:
        parts = {name: src.read(name) for name in src.namelist()}
    sheet = ET.fromstring(parts['xl/worksheets/sheet1.xml'])
    styles = ET.fromstring(parts['xl/styles.xml'])
    xfs = styles.find(tag('cellXfs'))
    formats = styles.find(tag('numFmts'))
    format_id = max([163]+[int(f.get('numFmtId')) for f in formats])+1
    ET.SubElement(formats, tag('numFmt'), numFmtId=str(format_id), formatCode='0.000000')
    formats.set('count', str(len(formats)))
    fills = styles.find(tag('fills'))
    grey_fill = len(fills)
    fill = ET.SubElement(fills, tag('fill'))
    pattern = ET.SubElement(fill, tag('patternFill'), patternType='solid')
    ET.SubElement(pattern, tag('fgColor'), rgb='FFF3F4F1')
    fills.set('count', str(len(fills)))

    def style(base, muted=False, decimal=False):
        xf = deepcopy(xfs[base])
        alignment = xf.find(tag('alignment'))
        if alignment is None:
            alignment = ET.SubElement(xf, tag('alignment'))
        alignment.set('wrapText', '1')
        alignment.set('vertical', 'center')
        xf.set('applyAlignment', '1')
        if muted:
            xf.set('fontId', '6')
            xf.set('fillId', str(grey_fill))
        if decimal:
            xf.set('numFmtId', str(format_id))
        index = len(xfs)
        xfs.append(xf)
        xfs.set('count', str(len(xfs)))
        return index

    body_style = style(6)
    dnp_style = style(6, muted=True)
    quantity_style = style(9)
    dnp_quantity_style = style(9, muted=True)
    text_style = style(12)
    dnp_text_style = style(12, muted=True)
    coord_style = style(9, decimal=True)
    sub_style = style(3)
    header_style = style(5)
    data = sheet.find(tag('sheetData'))
    expected = [cell_value(c) for c in data[3]]
    assert expected == headers, (template, expected, headers)
    data[0][0].find(tag('v')).text = title
    data[1][0].find(tag('v')).text = subtitle
    data[1][0].set('s', str(sub_style))
    data[1].set('ht', '34')
    for c in data[3]:
        c.set('s', str(header_style))
    for row in list(data)[4:]:
        data.remove(row)
    for number, values in enumerate(rows, 5):
        muted = headers[0] == 'Designators' and values[6] == 'Yes'
        row = ET.SubElement(data, tag('row'), r=str(number), ht='58' if headers[0]=='Designators' else '34', customHeight='1')
        for col, value in enumerate(values):
            st = dnp_style if muted else body_style
            if headers[0] == 'Designators':
                if col == 1:
                    st = dnp_quantity_style if muted else quantity_style
                elif col == 2:
                    st = dnp_text_style if muted else text_style
            elif col in (1, 2):
                st = coord_style
            elif col == 3:
                st = quantity_style
            put_cell(row, chr(65+col)+str(number), value, st)
    cols = sheet.find(tag('cols'))
    for i, width in enumerate(widths, 1):
        cols[i-1].set('width', str(width))
    last = len(rows)+4
    lastcol = chr(64+len(headers))
    validation = sheet.find(tag('dataValidations'))
    validation[0].set('sqref', ('G' if headers[0]=='Designators' else 'E')+'5:'+('G' if headers[0]=='Designators' else 'E')+str(last))
    insert = list(sheet).index(validation)
    sheet.insert(insert, ET.Element(tag('autoFilter'), ref='A4:'+lastcol+str(last)))
    merge = ET.Element(tag('mergeCells'), count='2')
    ET.SubElement(merge, tag('mergeCell'), ref='A1:'+lastcol+'1')
    ET.SubElement(merge, tag('mergeCell'), ref='A2:'+lastcol+'2')
    sheet.insert(insert+1, merge)
    ET.SubElement(sheet, tag('pageSetup'), paperSize='9', orientation='landscape', fitToWidth='1', fitToHeight='0')
    ET.SubElement(sheet.find(tag('sheetPr')), tag('pageSetUpPr'), fitToPage='1')
    guide = ET.fromstring(parts['xl/worksheets/sheet2.xml'])
    guide.find(tag('cols'))[0].set('width', '24')
    guide.find(tag('cols'))[1].set('width', '110')
    guide_data = guide.find(tag('sheetData'))
    for index, (label, value) in enumerate(notes, 14):
        row = ET.SubElement(guide_data, tag('row'), r=str(index), ht='62', customHeight='1')
        put_cell(row, 'A'+str(index), label, 22)
        put_cell(row, 'B'+str(index), value, 23)
    for name, doc in [('xl/worksheets/sheet1.xml', sheet), ('xl/worksheets/sheet2.xml', guide), ('xl/styles.xml', styles)]:
        parts[name] = ET.tostring(doc, encoding='utf-8', xml_declaration=True)
    temporary = output.with_suffix('.xlsx.tmp')
    with ZipFile(temporary, 'w', compression=ZIP_DEFLATED) as dst:
        for name, content in parts.items():
            dst.writestr(name, content)
    temporary.replace(output)
    with ZipFile(output) as check:
        assert check.testzip() is None
        for name in check.namelist():
            if name.endswith('.xml') or name.endswith('.rels'):
                ET.fromstring(check.read(name))
        actual = ET.fromstring(check.read('xl/worksheets/sheet1.xml')).find(tag('sheetData'))
        for expected_row, row in zip(rows, list(actual)[4:]):
            assert [str(v) if not isinstance(v, (int,float)) else format(v,'.12g') for v in expected_row] == [cell_value(c) for c in row]
        assert len(actual) == len(rows)+4


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kicad-cli')
    args = parser.parse_args()
    cli = find_kicad_cli(args.kicad_cli)
    templates = [ROOT/'LionCircuits-BOM.xlsx', ROOT/'LionCircuits-CPL.xlsx']
    archive = HARDWARE/'digi_box_v1.0_gerbers.zip'
    gerber_record = CHECKS/'gerber_export.json'
    inputs = [PCB, SCHEMATIC, PROJECT, *templates, archive, gerber_record, Path(__file__).resolve()]
    initial = {str(p.relative_to(ROOT)): sha256(p) for p in inputs}
    g = json.loads(gerber_record.read_text())
    assert all(sha256(HARDWARE/name)==expected for name, expected in g['source_sha256'].items()), 'Gerbers are stale'
    assert sha256(archive)==g['archive_sha256']
    assert g['settings']['origin'] == 'absolute, common to all files'
    with tempfile.TemporaryDirectory(prefix='digibox-lion-') as temporary:
        temp = Path(temporary)
        position = temp/'positions.csv'
        netlist = temp/'netlist.xml'
        subprocess.run([cli, 'pcb', 'export', 'pos', '--format', 'csv', '--units', 'mm', '--side', 'both', '--smd-only', '--exclude-fp-th', '--exclude-dnp', '-o', native_path(position, cli), native_path(PCB, cli)], check=True)
        subprocess.run([cli, 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', native_path(netlist, cli), native_path(SCHEMATIC, cli)], check=True)
        positions = {r['Ref']:r for r in csv.DictReader(io.StringIO(position.read_text(encoding='utf-8-sig')))}
        components = {}
        for comp in ET.parse(netlist).getroot().findall('./components/comp'):
            ref = comp.get('ref')
            components[ref] = dict(value=comp.findtext('value'), footprint=comp.findtext('footprint'), fields={f.get('name'):f.text or '' for f in comp.findall('./fields/field')})
    assert len(components)==55 and len(positions)==26
    expected_smd = {r for r,c in components.items() if c['footprint'].startswith(('Resistor_SMD:', 'Capacitor_SMD:'))}
    assert positions.keys() == expected_smd
    assert sum(r.startswith('R') for r in positions)==22
    assert set(r for r in positions if r.startswith('C'))=={'C3','C4','C110','C111'}
    with ZipFile(archive) as z:
        copper = z.read('digi_box-F_Cu.gtl').decode().splitlines()
        outline = z.read('digi_box-Edge_Cuts.gm1').decode()
    flashes = defaultdict(dict)
    active = None
    for line in copper:
        part = re.fullmatch(r'%TO\.P,([^,]+),([^,*]+)(?:,[^*]*)?\*%', line)
        if part:
            active = part.groups()
        elif line == '%TD*%':
            active = None
        flash = re.fullmatch(r'X(-?\d+)Y(-?\d+)D03\*', line)
        if flash and active and active[0] in positions:
            assert active[1] not in flashes[active[0]]
            flashes[active[0]][active[1]] = [int(v)/1e6 for v in flash.groups()]
    assert '%FSLAX46Y46*%' in outline and '%MOMM*%' in outline
    outline_xy = {(int(x)/1e6,int(y)/1e6) for x,y in re.findall(r'X(-?\d+)Y(-?\d+)D0[12]\*',outline)}
    assert outline_xy=={(50,-50),(150,-50),(50,-130),(150,-130)}
    cpl = []
    for ref in sorted(positions, key=natural):
        p = positions[ref]; c = components[ref]
        x,y,rotation = float(p['PosX']),float(p['PosY']),float(p['Rot'])%360
        assert p['Side']=='top' and p['Val']==c['value'] and p['Package']==c['footprint'].split(':')[-1]
        assert 50<x<150 and -130<y<-50
        assert set(flashes[ref])=={'1','2'}
        offset = 1.55 if ref.startswith('R') else 1.5625
        angle = math.radians(rotation)
        for pin, sign in [('1',-1),('2',1)]:
            expected = (x+sign*offset*math.cos(angle),y+sign*offset*math.sin(angle))
            assert math.dist(expected,flashes[ref][pin])<1e-6,(ref,pin,expected,flashes[ref])
        cpl.append([ref,x,y,rotation,'top',c['footprint']])
    groups = defaultdict(list)
    for ref,c in components.items():
        f=c['fields']; smd=ref in positions
        # J112 is a wire-entry site under the user's accepted pigtail assembly.
        mpn,manufacturer = (('','') if ref=='J112' else (f.get('MPN',''),f.get('Manufacturer','')))
        if smd:
            assert mpn and manufacturer, 'Missing SMT purchasing identity: '+ref
        groups[(c['value'],c['footprint'],mpn,manufacturer,'No' if smd else 'Yes','SMT' if smd else 'through_hole')].append(ref)
    bom=[]
    for key,refs in sorted(groups.items(), key=lambda item:(item[0][4]=='Yes',natural(sorted(item[1],key=natural)[0]))):
        value,footprint,mpn,manufacturer,dnp,technology=key
        refs=sorted(refs,key=natural)
        if technology=='SMT':
            if refs[0].startswith('R'):
                description=f'{value} ohm resistor; +/-1%; 0.25 W; 1206 (3216 metric); thick film'
            elif refs[0] in ['C3','C4']:
                description='1 nF ceramic capacitor; C0G/NP0; 50 V; +/-5%; 1206 (3216 metric)'
            else:
                description='100 nF ceramic capacitor; X7R; 50 V; +/-10%; 1206 (3216 metric)'
        else:
            description='CUSTOMER HAND ASSEMBLY - '+value
            if refs==['J112']:
                description='DO NOT FIT XH HEADER; customer solders SM-2P pigtail into J112; pin1 BAT+, pin2 BAT-'
            elif refs[0].startswith('RV'):
                description+='; fit either this onboard preset or its panel pot, never both per channel'
            elif value=='10u BP':
                description+='; 10 uF, 50 V BIPOLAR; no ordinary polarized substitute approved'
            elif value=='2u2 film':
                description+='; 2.2 uF non-polar film, 400 V reference, 20 mm lead spacing'
        bom.append([','.join(refs),len(refs),mpn,manufacturer,description,footprint,dnp,technology])
    assert len(bom)==37 and sum(r[1] for r in bom)==55
    assert sum(r[1] for r in bom if r[6]=='No')==26
    common_notes=[
        ('Project','VU3HZW Digi Box v1.0, ORIGINAL MIXED PCB, 100 x 80 mm. Source: hardware/digi_box.kicad_sch and hardware/digi_box.kicad_pcb. Not the 120 x 90 mm through-hole variant.'),
        ('Factory scope','User selected SMT-only factory assembly: fit 22 fixed resistors and 4 capacitors, all 1206, all TOP. Quantity is PER ONE PCB; set board quantity separately on the order.'),
        ('BOM / CPL scope','BOM: 37 grouped lines / 55 references; 26 fitted SMT and 29 through-hole references marked DNP=Yes. CPL: 26 fitted SMT positions only. DNP references deliberately have no CPL rows.'),
        ('DNP meaning','DNP=Yes here means DO NOT FIT AT LIONCIRCUITS. It does not mean the circuit works without these parts. The customer installs the through-hole components, jumpers and wiring afterwards.'),
        ('Gerber pairing','Use hardware/digi_box_v1.0_gerbers.zip ONLY, SHA256 '+sha256(archive)+'. Single board, not panelized. Do not use the through_hole variant archive.'),
        ('Origin / axes','Coordinates use the existing Gerbers absolute origin: X RIGHT, Y UP, units mm. Outline: X=50..150, Y=-130..-50. Negative Y is intentional. No drill-origin shift, local-board translation or mirroring applied.'),
        ('Rotation','Counter-clockwise degrees viewed from TOP, normalized to 0..359.999999. All fitted parts are non-polar 2-pad 1206 parts. Centres and orientation checked against both pad flashes in the existing front-copper Gerber.'),
        ('Placement basis','Native KiCad position export, not schematic coordinates. Every CPL designator matches a BOM entry with DNP=No. Footprint column retains the exact KiCad footprint name, including hand-solder pad geometry.'),
        ('Sourcing status','Fitted SMT MPNs/manufacturers copied from the saved schematic. No substitutes selected; no live stock, pricing, lifecycle or order check is claimed. Existing manufacturer references: hardware/datasheets/.'),
        ('Manual assembly','C1/C2/C103 remain 10 uF 50 V BIPOLAR in the saved design. Capacitor alternatives discussed in chat were not applied. RV1/RV2 are alternatives to panel pots; use one control per channel.'),
        ('Battery connection','J112 XH header is NOT fitted. Customer solders matching SM-2P pigtail into the existing pads, pin1 BAT+, pin2 BAT-, with enclosure strain relief. Its obsolete header MPN is blanked in this assembly export only.'),
        ('Paste / engineering','Existing Gerber ZIP is the original bare-board package and has NO solder-paste layers. Supply a native F.Paste export if requested for stencil/assembly engineering. Enlarged hand-solder pads require assembler review; this export is not fabrication release.'),
        ('Upload worksheets','Select BOM in BOM.xlsx and CPL in CPL.xlsx. Guidelines is explanatory, not the table to import. Original LionCircuits template headers and enum values are preserved.'),
    ]
    outputs=[ROOT/'BOM.xlsx',ROOT/'CPL.xlsx']
    write_book(templates[0],outputs[0],['Designators','Quantity','MPN','Manufacturer','Description','Footprint','DNP','Technology'],bom,
               'VU3HZW Digi Box v1.0 - LionCircuits BOM','Original 100 x 80 mm mixed PCB | PER BOARD | Factory: 26 SMT parts | 29 through-hole references: customer assembly',common_notes,[27,10,29,16,58,50,9,17])
    write_book(templates[1],outputs[1],['Designator','X (mm)','Y (mm)','Rotation CCW','Side','Footprint'],cpl,
               'VU3HZW Digi Box v1.0 - LionCircuits CPL','26 TOP-side SMT positions | mm | SAME ABSOLUTE ORIGIN AS MIXED-BOARD GERBERS | Negative Y is intentional',common_notes,[17,16,16,19,13,61])
    assert initial=={str(p.relative_to(ROOT)):sha256(p) for p in inputs},'Export changed an input'
    record=dict(generated_UTC=datetime.now(timezone.utc).isoformat(),assembly_variant='original_mixed_100x80',factory_scope='26 SMT passives only; customer hand-assembles through-hole parts',
                board_quantity_basis=1,inputs_sha256=initial,outputs_sha256={p.name:sha256(p) for p in outputs},
                BOM=dict(sheet='BOM',grouped_lines=37,references=55,fitted_SMT=26,customer_hand_assembly_DNP=29,all_fitted_MPNs_present=True),
                CPL=dict(sheet='CPL',positions=26,side='top',units='mm',origin='same absolute origin as supplied mixed-board Gerbers',Y_axis='up',rotation='CCW viewed from top, normalized [0,360)',outline_xy_mm=[[50,-130],[150,-50]],
                         all_52_pad_positions_match_Gerber=True,all_fitted_BOM_references_match=True,rows=cpl),
                inputs_unchanged=True,templates_preserved=True,live_sourcing_checked=False,fabrication_order_placed=False,
                limitations=['No solder-paste layers in existing bare-board Gerber ZIP; native F.Paste export may be required by assembler.',
                             'No new component substitutions, physical qualification, assembly process approval or fabrication release.'])
    (CHECKS/'lioncircuits_assembly.json').write_text(json.dumps(record,indent=2)+'\n')
    print('Created BOM.xlsx: 37 groups / 55 references; fit 26 SMT, DNP 29 THT.')
    print('Created CPL.xlsx: 26 top-side SMT positions; all 52 pad centres/orientations match existing Gerbers.')


if __name__=='__main__':
    main()
