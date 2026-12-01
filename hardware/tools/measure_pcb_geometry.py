"""Read-only native pad/courtyard/access audit, geometry only; no SaveBoard calls."""
import pcbnew as p, json, math, hashlib, argparse, xml.etree.ElementTree as ET
from pathlib import Path

def main():
    base=Path(__file__).resolve().parents[1]
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=base/'checks/pcb_geometry.json')
    args=parser.parse_args()
    b=p.LoadBoard(str(base/'digi_box.kicad_pcb'))
    fs={f.GetReference():f for f in b.GetFootprints()}
    ls=p.LSET();ls.AddLayer(p.F_CrtYd)
    def xy(v):return [round(p.ToMM(v.x)-50,5),round(p.ToMM(v.y)-50,5)]
    def bbox(v):return [round(p.ToMM(x)-50,5) for x in (v.GetX(),v.GetY(),v.GetRight(),v.GetBottom())]
    def gap(a,b):return math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))
    def overlap(a,b):return min(a[2],b[2])>max(a[0],b[0]) and min(a[3],b[3])>max(a[1],b[1])
    cs={r:bbox(f.GetLayerBoundingBox(ls)) for r,f in fs.items()}
    pads={(r,pa.GetNumber()):dict(xy=xy(pa.GetPosition()),bbox=bbox(pa.GetBoundingBox()),net=pa.GetNetname(),size=[p.ToMM(pa.GetSize().x),p.ToMM(pa.GetSize().y)],drill=[p.ToMM(pa.GetDrillSize().x),p.ToMM(pa.GetDrillSize().y)]) for r,f in fs.items() for pa in f.Pads()}
    root=ET.parse(base/'checks/netlist.xml')
    expected={(n.get('ref'),n.get('pin')):net.get('name') for net in root.findall('./nets/net') for n in net.findall('node')}
    assert {k:v['net'] for k,v in pads.items() if not k[0].startswith('H')}==expected
    r=dict(date='2026-12-01',native_CAD_modified=False,source_sha256={fn:hashlib.sha256((base/fn).read_bytes()).hexdigest() for fn in ['digi_box.kicad_pcb','digi_box.kicad_sch','digi_box.kicad_pro']},units='mm relative to PCB top-left (native origin50,50)',footprints={},pads=[dict(ref=k[0],pin=k[1],**v) for k,v in pads.items()],courtyard_collisions=[],reference_envelopes=[],reference_text_courtyard_overlap_candidates=[],straight_line_pad_distances=[],routing_lower_bounds={})
    for ref,f in sorted(fs.items()):
     refbox=bbox(f.Reference().GetBoundingBox())
     r['footprints'][ref]=dict(value=f.GetValue(),footprint=str(f.GetFPID().GetLibNickname())+':'+str(f.GetFPID().GetLibItemName()),xy=xy(f.GetPosition()),orientation=f.GetOrientationDegrees(),courtyard=cs[ref],nearest_courtyards=sorted([dict(ref=s,gap_mm=round(gap(cs[ref],v),4)) for s,v in cs.items() if s!=ref],key=lambda a:a['gap_mm'])[:4],reference_box=refbox)
     for other,c in cs.items():
      if other!=ref and overlap(refbox,c):r['reference_text_courtyard_overlap_candidates'].append(dict(reference=ref,obscured_by=other))
    for i,ref in enumerate(fs):
     for other in list(fs)[i+1:]:
      if overlap(cs[ref],cs[other]):r['courtyard_collisions'].append([ref,other])
    for ref,f in fs.items():
     if not ref.startswith('J') or ref.startswith('JP'):continue
     env=cs[ref];method='XH header courtyard as reference mated plan reserve; not grip clearance'
     if ref in ['J1','J2']:
      ps=[v['xy'] for (rr,pin),v in pads.items() if rr==ref]
      if max(q[1] for q in ps)-min(q[1] for q in ps)<.0001:
       env=[min(q[0] for q in ps)-1.95,ps[0][1]-5.7,max(q[0] for q in ps)+1.95,ps[0][1]+5.7]
      else:
       assert max(q[0] for q in ps)-min(q[0] for q in ps)<.0001
       env=[ps[0][0]-5.7,min(q[1] for q in ps)-1.95,ps[0][0]+5.7,max(q[1] for q in ps)+1.95]
      method='VH N-type reference11.82mm width x conservative11.4mm depth union; not exact physical model'
     r['reference_envelopes'].append(dict(ref=ref,envelope=env,method=method,nearest=sorted([dict(ref=s,gap_mm=round(gap(env,v),4),overlap=overlap(env,v)) for s,v in cs.items() if s!=ref],key=lambda a:a['gap_mm'])[:5],purchased_fit_verified=False))
    pairs=[(('C110','1'),('U1','5')),(('C110','2'),('Q2','3')),(('C111','1'),('Q3','2')),(('R111','1'),('Q3','2')),(('R117','2'),('Q3','2')),(('R120','2'),('Q3','2')),(('R118','2'),('Q1','2')),(('R119','2'),('Q1','2')),(('J103','3'),('JP3','1')),(('J103','4'),('JP3','3')),(('JP3','2'),('R110','1')),(('J104','1'),('C3','1')),(('J102','1'),('C4','1')),(('J110','3'),('J107','1')),(('J111','3'),('J107','2')),(('J110','2'),('J111','2'))]
    for a,z in pairs:
     assert a in pads and z in pads
     r['straight_line_pad_distances'].append(dict(a='.'.join(a),b='.'.join(z),a_net=pads[a]['net'],b_net=pads[z]['net'],distance_mm=round(math.dist(pads[a]['xy'],pads[z]['xy']),4)))
    for ref in ['RV1','RV2','JP1','JP2','JP3','JP4']:
     print(ref,r['footprints'][ref]['nearest_courtyards'])
    for env in r['reference_envelopes']:print('PLUG',env['ref'],env['nearest'][:3])
    for val in r['straight_line_pad_distances']:print('DIST',val)
    r['zones']=[]
    for z in b.Zones():
     bb=bbox(z.GetBoundingBox());r['zones'].append(dict(name=z.GetZoneName(),bbox=bb,rule_area=z.GetIsRuleArea(),tracks_blocked=z.GetDoNotAllowTracks(),pads_blocked=z.GetDoNotAllowPads(),vias_blocked=z.GetDoNotAllowVias(),pours_blocked=z.GetDoNotAllowZoneFills()))
    r['silk_board_text']=[dict(text=d.GetText(),xy=xy(d.GetPosition()),height_mm=p.ToMM(d.GetTextSize().y),thickness_mm=p.ToMM(d.GetTextThickness())) for d in b.GetDrawings() if isinstance(d,p.PCB_TEXT) and d.GetLayer()==p.F_SilkS]
    r['dwgs_user_text']=[d.GetText() for d in b.GetDrawings() if isinstance(d,p.PCB_TEXT) and d.GetLayer()==p.Dwgs_User]
    # Fabrication outline geometry only: ignore F.Fab text/values so they cannot
    # artificially enlarge the component-body envelope. Bounding boxes are still
    # screening for rounded/non-rectangular bodies, not solid 3D collision models.
    body_boxes={}
    for ref,f in fs.items():
     shapes=[bbox(g.GetBoundingBox()) for g in f.GraphicalItems() if g.GetLayer()==p.F_Fab and isinstance(g,p.PCB_SHAPE)]
     if shapes:body_boxes[ref]=[min(a[0] for a in shapes),min(a[1] for a in shapes),max(a[2] for a in shapes),max(a[3] for a in shapes)]
    r['fab_graphic_body_envelopes']=body_boxes
    r['reference_text_body_bbox_overlap_candidates']=[]
    for ref,f in fs.items():
     rb=bbox(f.Reference().GetBoundingBox())
     for other,bb in body_boxes.items():
      if other!=ref and overlap(rb,bb):r['reference_text_body_bbox_overlap_candidates'].append(dict(reference=ref,body=other,reference_box=rb,body_box=bb))
    print('BODY_TEXT_CANDIDATES',r['reference_text_body_bbox_overlap_candidates'])
    # Recheck all ground pads, mounting reserves and split-component orientation.
    assert len([v for v in pads.values() if v['net']=='GND_PC'])==18
    assert len([v for v in pads.values() if v['net']=='GND_RADIO'])==8
    for key,v in pads.items():
     if key[0].startswith('H'):continue
     assert not overlap(v['bbox'],[53.5,0,56.5,80])
     for hx,hy in [(5,5),(95,5),(5,75),(95,75)]:assert not overlap(v['bbox'],[hx-4,hy-4,hx+4,hy+4])
     if v['net']=='GND_PC':assert v['bbox'][2]<53.5
     if v['net']=='GND_RADIO':assert v['bbox'][0]>56.5
    for ref,pp,rp in [('T1',['1','4'],['5','8']),('T2',['5','8'],['1','4']),('U1',['1','2','3'],['4','5','6'])]:
     assert all(pads[ref,pin]['bbox'][2]<53.5 for pin in pp)
     assert all(pads[ref,pin]['bbox'][0]>56.5 for pin in rp)
    assert pads['J105','1']['net']!=pads['J105','2']['net']
    assert all(pads['J105',pin]['net'] not in ['GND_PC','GND_RADIO'] for pin in ['1','2'])
    r['ground_domain_and_all_functional_pad_keepout_checks_pass']=True
    r['track_via_count']=len(list(b.GetTracks()));r['copper_pours']=sum(not z.GetIsRuleArea() for z in b.Zones())
    r['parity_pad_net_entries']=len(expected)
    r['functional_parts']=len(fs)-4
    r['nominal_minimum_pad_annular_allowance_mm']=min((min(v['size'])-max(v['drill']))/2 for k,v in pads.items() if max(v['drill'])>0 and not k[0].startswith('H'))
    r['minimum_PTH_drill_mm']=min(v['drill'][0] for k,v in pads.items() if v['drill'][0]>0 and not k[0].startswith('H'))
    args.output.write_text(json.dumps(r,indent=2)+'\n')
    print('ZONES',r['zones']);print('SILK',r['silk_board_text']);print('REFERENCE_OVERLAP',r['reference_text_courtyard_overlap_candidates'])

if __name__ == '__main__':
    main()
