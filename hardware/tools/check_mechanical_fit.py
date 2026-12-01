#!/usr/bin/env python3
"""Read-only routing inventory and provisional fit study; use KiCad Python.

Reference envelopes and design allowances are explicit; this does not validate
purchased plugs or a selected enclosure and never writes native CAD.
"""
from pathlib import Path
import json,math,hashlib,argparse,xml.etree.ElementTree as ET
import pcbnew as pcb

BASE=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def box(b):return [round(pcb.ToMM(x)-50,4) for x in (b.GetX(),b.GetY(),b.GetRight(),b.GetBottom())]
def overlap(a,b):return min(a[2],b[2])>max(a[0],b[0]) and min(a[3],b[3])>max(a[1],b[1])
def gap(a,b):return math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--output',type=Path,default=BASE/'checks/mechanical_fit.json')
 args=parser.parse_args()
 board=pcb.LoadBoard(str(BASE/'digi_box.kicad_pcb'))
 project=json.loads((BASE/'digi_box.kicad_pro').read_text())
 footprints={f.GetReference():f for f in board.GetFootprints()}
 layer=pcb.LSET();layer.AddLayer(pcb.F_CrtYd)
 courts={r:box(f.GetLayerBoundingBox(layer)) for r,f in footprints.items()}
 pads={(r,p.GetNumber()):p for r,f in footprints.items() for p in f.Pads()}
 def net(ref,pin):return pads[(ref,pin)].GetNetname()
 tracks=list(board.GetTracks());zones=list(board.Zones())
 assert len([z for z in zones if z.GetIsRuleArea()])==5
 assert len([z for z in zones if not z.GetIsRuleArea()])==4
 assert all(z.IsFilled() for z in zones if not z.GetIsRuleArea())
 board.BuildConnectivity();board.GetConnectivity().RecalculateRatsnest()
 assert board.GetConnectivity().GetUnconnectedCount(False)==0
 grounds={}
 for (r,pin),p in pads.items():
  n=p.GetNetname()
  if n in ['GND_PC','GND_RADIO','Net-(J105-SPK_+)','Net-(J105-SPK_-)']:
   grounds.setdefault(n,[]).append({'ref':r,'pin':pin,'pad_bbox_mm':box(p.GetBoundingBox())})
 assert len(grounds['GND_PC'])==18 and len(grounds['GND_RADIO'])==8
 assert all(p['pad_bbox_mm'][2]<53.5 for p in grounds['GND_PC'])
 assert all(p['pad_bbox_mm'][0]>56.5 for p in grounds['GND_RADIO'])
 assert net('J105','1') not in ['GND_PC','GND_RADIO']
 assert net('J105','2') not in ['GND_PC','GND_RADIO']
 assert net('J105','1')!=net('J105','2')
 for pin in ['1','2','4','5']:
  assert net('J110',pin)==net('J111',pin)
 assert net('J110','3')==net('J107','1')
 assert net('J111','3')==net('J107','2')
 assert net('J110','3')!=net('J111','3')
 assert len({net('J110','1'),net('J103','1'),net('J112','1')})==3
 root=ET.parse(BASE/'checks/netlist.xml')
 headers=[c.get('ref') for c in root.findall('./components/comp') if c.get('ref').startswith('J') and not c.get('ref').startswith('JP')]
 assert len(headers)==12
 envelope_results=[]
 for ref in headers:
  f=footprints[ref]
  if ref in ['J1','J2']:
   # JST VH N-type: 11.82 width,10.5 depth,16.5 mounted height.
   # Depth relative to the pin row is conservatively unioned for the two
   # possible latch directions: +/-5.7 =>11.4, not an exact housing outline.
   xy=[(pcb.ToMM(p.GetPosition().x)-50,pcb.ToMM(p.GetPosition().y)-50) for p in f.Pads()]
   if max(q[1] for q in xy)-min(q[1] for q in xy)<.0001:
    xmin,xmax=min(q[0] for q in xy),max(q[0] for q in xy);y=xy[0][1]
    env=[xmin-1.95,y-5.7,xmax+1.95,y+5.7]
   else:
    assert max(q[0] for q in xy)-min(q[0] for q in xy)<.0001
    env=[xy[0][0]-5.7,min(q[1] for q in xy)-1.95,xy[0][0]+5.7,max(q[1] for q in xy)+1.95]
   family='VH N-type reference, conservative latch-direction union';height=16.5
   method='11.82mm nominal housing width;11.4mm conservative depth union versus10.5mm actual nominal assembly depth'
  else:
   # XHP nominal body is no larger in plan than the top-entry reference
   # header. Use its KiCad courtyard as a conservative mated plan reserve.
   env=courts[ref];family='XH top-entry reference';height=9.8
   method='Existing reference header courtyard retained as conservative mated plan reserve; manufacturer assembly height9.8mm'
  touching=[r for r,c in courts.items() if r!=ref and overlap(env,c)]
  nearby=sorted(({'ref':r,'gap_mm':round(gap(env,c),4)} for r,c in courts.items() if r!=ref),key=lambda x:x['gap_mm'])[:3]
  envelope_results.append({'reference':ref,'reference_family':family,'mounted_height_mm':height,'plan_envelope_mm':[round(x,4) for x in env],'envelope_method':method,'neighbor_courtyard_overlaps':touching,'nearest_courtyards':nearby,'purchased_plug_fit_verified':False})
 h,t,er=1.51,.035,4.5
 w=project['net_settings']['classes'][0]['diff_pair_width'];s=project['net_settings']['classes'][0]['diff_pair_gap']
 z0=87/math.sqrt(er+1.41)*math.log(5.98*h/(.8*w+t));zdiff=2*z0*(1-.48*math.exp(-.96*s/h))
 vb=net('J110','1');cls=project['net_settings']['netclass_assignments'].get(vb,['Default'])
 r={'date':'2026-12-01','revision':'v1.0','scope':'Native routing inventory, ground-domain check, reference plug envelopes and provisional enclosure space budget',
 'source_sha256':{p.name:sha(p) for p in [BASE/'digi_box.kicad_pcb',BASE/'digi_box.kicad_sch',BASE/'digi_box.kicad_pro']},
 'native_CAD_modified':False,'track_and_via_count':len(tracks),'actual_copper_pours':sum(not z.GetIsRuleArea() for z in zones),'rule_areas':sum(z.GetIsRuleArea() for z in zones),'routing_complete':True,
 'ground_pad_checks':{'GND_PC':len(grounds['GND_PC']),'GND_RADIO':8,'all_PC_ground_pad_copper_left_of_x53_5':True,'all_radio_ground_pad_copper_right_of_x56_5':True,'floating_RX_pair_separate_from_both_grounds':True,'positions':grounds},
 'USB':{'pass_through_VBUS_Dminus_GND_shield_nets_match':True,'Dplus_via_J107_matches':True,'CAT_VBUS_separate_from_UART_plus5_and_BAT':True,'VBUS_native_net':vb,'VBUS_current_class':cls,'USB_impedance_qualified':False,'actual_routed_lengths_available':True,
 'nominal_approximation':{'method':'TI SLVA531A section7.1 equations1,2; uncoated edge-coupled microstrip over opposite solid plane','h_mm':h,'t_mm':t,'er':er,'width_mm':w,'gap_mm':s,'single_ended_ohm':round(z0,2),'differential_ohm':round(zdiff,2),'limits':'Screening only; actual fabricator dielectric, solder mask and coplanar top ground require a solver. Unused differential defaults; actual data tracks are0.30mm and the switched path is not a coupled pair.'}},
 'reference_plug_checks':envelope_results,'complete_mated_plug_or_enclosure_3D_models_present':False,
 'enclosure':{'user_selected_enclosure':False,'mounting_pattern_mm':[90,70],'PCB_only':{'usable_bay_width_depth_mm':[110,90],'per_side_board_allowance_mm':5,'floor_to_PCB_underside_mm':6,'board_mm':1.6,'highest_reference_mated_header_above_board_mm':16.5,'wire_exit_allowance_mm':10,'roof_margin_mm':3,'height_budget_mm':37.1,'rounded_usable_internal_height_mm':40},
 'whole_box_provisional':{'usable_internal_width_depth_height_mm':[180,140,50],'PCB_bay_mm':[110,90],'side_accessory_bay_width_depth_mm':[70,90],'front_panel_hardware_strip_depth_mm':25,'rear_panel_hardware_strip_depth_mm':25,'module_packing_verified':False,'limits':'Space budget only; actual hub/UART/soundcard/battery dimensions and panel part rear projections remain to lay out before enclosure purchase.'}},
 'ground_fill_intent':{'B_Cu':'Separate GND_PC and GND_RADIO zones within their domains; reference-plane anti-pad/crossover gaps recorded in pcb_routing.json','F_Cu':'Optional same-domain connected ground fill after tracks; no floating islands or cross-barrier copper','avoid':'No bond of RX speaker return to either plane; no copper across 3mm separation or screw reserves','not_implemented':False},
 'limits':['Routed copper has a separate native DRC and routing audit; this report checks mechanical reference envelopes only','Reference envelopes do not certify generic purchased plugs, grip force, cable bends or tolerance stackups','Enclosure and full module packing unqualified; dimensions are usable internal allowances, not external box dimensions','CAT D+-only external selector remains a known discontinuity requiring complete-harness USB testing']}
 r['USB']['front_selector_harness_space_study']={
  'PCB_front_edge_from_front_wall_mm':30,
  'J107_from_PCB_front_edge_mm':round(pcb.ToMM(footprints['J107'].GetPosition().y)-50,4),
  'J107_from_front_wall_mm':round(pcb.ToMM(footprints['J107'].GetPosition().y)-50+30,4),
  'assumed_selector_contact_depth_from_front_wall_mm':[0,25],
  'conditional_Dplus_out_and_back_wire_lower_bound_mm':[round(2*max(0,pcb.ToMM(footprints['J107'].GetPosition().y)-50+30-depth),4) for depth in [25,0]],
  'limits':'Conditional straight-line lower bounds for the provisional floorplan; actual switch location, contacts and wire bends unknown. This is extra single-line D+ wiring, not a qualified USB pair.'}
 r['enclosure']['whole_box_provisional']['floorplan_mm']={
  'coordinate_origin':'Inside front-left corner; x across width, y toward rear',
  'PCB_rectangle':[5,30,105,110],
  'PCB_bay':[0,25,110,115],
  'accessory_bay':[110,25,180,115],
  'front_hardware_strip':[0,0,180,25],
  'rear_hardware_strip':[0,115,180,140],
  'PCB_mount_centres':[[10,35],[100,35],[10,105],[100,105]]}
 r['USB'].pop('nominal_approximation',None)
 args.output.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps({k:r[k] for k in ['track_and_via_count','actual_copper_pours','rule_areas','enclosure']},indent=2))
 for e in envelope_results:
  print(e['reference'],'reserve overlaps:',e['neighbor_courtyard_overlaps'],'nearest:',e['nearest_courtyards'][0])
 print('CAT VBUS class:',cls)

if __name__=='__main__':main()
