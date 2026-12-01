#!/usr/bin/env python3
"""Read-only native routed-board audit. Run with KiCad's bundled Python.

Checks the existing board against its saved schematic XML and the approved
placement snapshot. Does not generate, route, fill or save CAD.
"""
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
import xml.etree.ElementTree as ET
import pcbnew as p

BASE = Path(__file__).resolve().parents[1]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def xy(v):
    return [round(p.ToMM(v.x)-50, 6), round(p.ToMM(v.y)-50, 6)]

def audit():
    paths = ['digi_box.kicad_pcb', 'digi_box.kicad_sch', 'digi_box.kicad_pro']
    hashes = {n: sha(BASE/n) for n in paths}
    b = p.LoadBoard(str(BASE/paths[0]))
    old = json.loads((BASE/'checks/placement_baseline.json').read_text())
    export = json.loads((BASE/'checks/export_receipt.json').read_text())
    assert export['schematic_sha256'] == hashes['digi_box.kicad_sch']
    assert export['outputs_sha256']['checks/netlist.xml'] == sha(BASE/'checks/netlist.xml')
    root = ET.parse(BASE/'checks/netlist.xml')
    expected = {(node.get('ref'), node.get('pin')): net.get('name')
                for net in root.findall('./nets/net') for node in net.findall('node')}
    components = {c.get('ref'): c for c in root.findall('./components/comp')}
    fs = {f.GetReference(): f for f in b.GetFootprints()}
    assert len(fs) == 59
    actual = {}
    oldpads = {(a['ref'], a['pin']): a for a in old['pads']}
    for ref, f in fs.items():
        rec = old['footprints'][ref]
        assert xy(f.GetPosition()) == rec['xy'], ref
        assert abs(f.GetOrientationDegrees()-rec['orientation']) < 1e-6, ref
        assert f.GetValue() == rec['value'], ref
        fid = str(f.GetFPID().GetLibNickname())+':'+str(f.GetFPID().GetLibItemName())
        assert fid == rec['footprint'], ref
        if ref in components:
            assert f.GetPath().AsString().endswith('/'+components[ref].findtext('tstamps').strip()), ref
        for a in f.Pads():
            key = (ref, a.GetNumber())
            assert xy(a.GetPosition()) == oldpads[key]['xy'], key
            assert a.GetNetname() == oldpads[key]['net'], key
            if ref in components:
                actual[key] = a.GetNetname()
    assert actual == expected and len(actual) == 149
    assert b.GetCopperLayerCount() == 2
    assert abs(p.ToMM(b.GetDesignSettings().GetBoardThickness())-1.6) < 1e-6
    edges = [d for d in b.GetDrawings() if d.GetLayer() == p.Edge_Cuts]
    vertices = Counter(tuple(xy(pt)) for d in edges for pt in [d.GetStart(), d.GetEnd()])
    assert len(edges) == 4
    assert vertices == Counter({(0,0):2, (100,0):2, (100,80):2, (0,80):2})
    rules = [z for z in b.Zones() if z.GetIsRuleArea()]
    assert len(rules) == 5
    assert all(z.GetDoNotAllowTracks() and z.GetDoNotAllowVias() and z.GetDoNotAllowZoneFills() for z in rules)
    barrier = next(z for z in rules if z.GetDoNotAllowPads())
    bb = barrier.GetBoundingBox()
    assert [round(p.ToMM(v)-50,6) for v in [bb.GetX(),bb.GetY(),bb.GetRight(),bb.GetBottom()]] == [53.5,0,56.5,80]
    lengths = defaultdict(float)
    distribution = defaultdict(float)
    widths = Counter()
    vias = Counter()
    segments = []
    for t in b.GetTracks():
        name = t.GetNetname()
        assert name and not name.startswith('unconnected-')
        isvia = isinstance(t,p.PCB_VIA)
        if isvia:
            vias[name] += 1
            assert abs(p.ToMM(t.GetWidth(p.F_Cu))-.8) < 1e-6
            assert abs(p.ToMM(t.GetDrill())-.4) < 1e-6
            points = [xy(t.GetPosition())]
            width = .8
        else:
            points = [xy(t.GetStart()),xy(t.GetEnd())]
            width = p.ToMM(t.GetWidth())
            assert round(width,6) in [.3,.5]
            length = math.dist(*points)
            assert length > 0
            lengths[name] += length
            layer = b.GetLayerName(t.GetLayer())
            distribution[layer] += length
            widths[round(width,6)] += 1
            segments.append(dict(net=name,layer=layer,width_mm=width,points=points,length_mm=round(length,5)))
        left = all(q[0]+width/2 <= 53.5+1e-6 for q in points)
        right = all(q[0]-width/2 >= 56.5-1e-6 for q in points)
        assert left or right, (name, points)
        assert all(.5 <= q[0]-width/2 and q[0]+width/2 <= 99.5 and
                   .5 <= q[1]-width/2 and q[1]+width/2 <= 79.5 for q in points)
    zones = [z for z in b.Zones() if not z.GetIsRuleArea()]
    assert len(zones) == 4
    zone_reports = []
    backs = {}
    for z in zones:
        net = z.GetNetname()
        assert net in ['GND_PC','GND_RADIO']
        assert z.IsFilled()
        assert z.GetPadConnection() == p.ZONE_CONNECTION_THERMAL
        assert z.GetIslandRemovalMode() == p.ISLAND_REMOVAL_MODE_ALWAYS
        assert abs(p.ToMM(z.GetThermalReliefGap())-.3) < 1e-6
        assert abs(p.ToMM(z.GetThermalReliefSpokeWidth())-.3) < 1e-6
        poly = z.GetFilledPolysList(z.GetLayer())
        assert poly.OutlineCount() > 0
        for i in range(poly.OutlineCount()):
            bb = poly.COutline(i).BBox()
            if net == 'GND_PC': assert p.ToMM(bb.GetRight()) <= 103.5+1e-6
            else: assert p.ToMM(bb.GetX()) >= 106.5-1e-6
        zone_reports.append(dict(name=z.GetZoneName(),net=net,layer=b.GetLayerName(z.GetLayer()),
                                 area_mm2=round(poly.Area()/1e12,3),filled_outlines=poly.OutlineCount(),
                                 clearance_mm=p.ToMM(z.GetLocalClearance()),thermal_gap_mm=.3,thermal_spoke_mm=.3,
                                 remove_unconnected_islands=True))
        if z.GetLayer() == p.B_Cu: backs[net] = poly
    usb_names = ['Net-(J107-CAT_D+_IN)','Net-(J107-CAT_D+_OUT)','Net-(J110-D-)']
    usb = []
    # Samples measure native fill under trace centers; header anti-pads/crossovers
    # remain visible as gaps. This is not an impedance or USB qualification test.
    for name in usb_names:
        traces = [t for t in segments if t['net']==name]
        assert traces and all(t['layer']=='F.Cu' and t['width_mm']==.3 for t in traces)
        assert vias[name] == 0
        covered = total = 0
        uncovered = []
        for t in traces:
            a,z = t['points']
            for i in range(max(1,math.ceil(t['length_mm']/.1))):
                f=(i+.5)/max(1,math.ceil(t['length_mm']/.1))
                q=[a[k]+f*(z[k]-a[k]) for k in [0,1]]
                v=p.VECTOR2I(p.FromMM(q[0]+50),p.FromMM(q[1]+50))
                total += 1
                if backs['GND_PC'].Contains(v): covered += 1
                else: uncovered.append([round(x,3) for x in q])
        usb.append(dict(net=name,length_mm=round(lengths[name],4),layer='F.Cu',vias=0,
                        reference_sample_spacing_mm=.1,back_ground_samples=covered,total_samples=total,
                        uncovered_centerline_samples_mm=uncovered,
                        controlled_impedance_qualified=False))
    assert actual['J105','1'] != actual['J105','2']
    assert all(actual['J105',pin] not in ['GND_PC','GND_RADIO'] for pin in ['1','2'])
    for net in ['+5V_PC','BAT_RADIO','Net-(J110-VBUS)']:
        assert all(t['width_mm']==.5 for t in segments if t['net']==net)
    b.BuildConnectivity()
    b.GetConnectivity().RecalculateRatsnest()
    native_unconnected = b.GetConnectivity().GetUnconnectedCount(False)
    assert native_unconnected == 0, native_unconnected
    drc_path = BASE/'checks/pcb_routing_drc.json'
    assert drc_path.stat().st_mtime >= (BASE/'digi_box.kicad_pcb').stat().st_mtime, 'Re-run native DRC after the last board save'
    drc = json.loads(drc_path.read_text())
    assert not drc['violations'] and not drc['unconnected_items'] and not drc['schematic_parity']
    silk = [d.GetText() for d in b.GetDrawings() if isinstance(d,p.PCB_TEXT) and d.GetLayer()==p.F_SilkS]
    assert 'Designed by VU3HZW v1.0' in silk
    report = dict(date='2026-12-01',revision='v1.0',native_CAD_modified=False,native_parser=p.GetBuildVersion(),
                  source_sha256=hashes,placement_baseline_sha256=sha(BASE/'checks/placement_baseline.json'),netlist_sha256=sha(BASE/'checks/netlist.xml'),
                  native_DRC_sha256=sha(BASE/'checks/pcb_routing_drc.json'),
                  components_values_footprints_paths_and_all_pad_nets_match=True,
                  placement_and_pad_positions_unchanged=True,functional_positions=55,mechanical_positions=4,
                  pad_net_entries_checked=149,outline_mm=[100,80],thickness_mm=1.6,copper_layers=2,
                  track_segments=len(segments),track_width_counts_mm=dict(widths),track_length_mm=round(sum(lengths.values()),3),
                  length_per_layer_mm={k:round(v,3) for k,v in distribution.items()},
                  vias=sum(vias.values()),vias_per_net=dict(vias),
                  ground_stitching_vias=vias['GND_PC']+vias['GND_RADIO'],
                  routed_net_lengths_mm={k:round(v,4) for k,v in sorted(lengths.items())},
                  zones=zone_reports,rule_areas=5,full_height_3mm_separation_preserved=True,
                  speaker_input_floating=True,native_unconnected_count=native_unconnected,
                  native_DRC=dict(violations=0,unconnected_items=0,schematic_parity=0,exclusions_added=False),
                  USB_data=usb,gerbers_generated=False,fabrication_released=False,
                  limits=['Native connectivity/geometry checks do not qualify physical parts or mated connectors.',
                          'CAT D+-only panel switching/header/harness is not a controlled-impedance USB channel.',
                          'Independent radio battery and direct conductive CAT USB exception are unchanged.',
                          'Actual module startup, complete USB load, enclosure and RF/audio prototype tests remain open.'])
    assert hashes == {n:sha(BASE/n) for n in paths}, 'Read-only audit changed CAD'
    (BASE/'checks/pcb_routing.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ['track_segments','vias','ground_stitching_vias','track_length_mm','native_DRC','source_sha256']},indent=2))

if __name__=='__main__':
    audit()
