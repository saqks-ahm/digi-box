"""Check the consolidated concept against accepted records; not KiCad ERC or electrical simulation."""
from pathlib import Path
from collections import defaultdict,Counter
from itertools import product
import json,heapq,math,hashlib,shutil
root=Path(__file__).resolve().parents[2]; here=root/'design_evidence/connections'
r=json.loads((here/'connections.json').read_text());m=json.loads((root/'manifest.json').read_text())
parts={p['reference']:p for p in r['parts']}; checks=[]
def pin(ref,num):return parts[ref]['pins'][str(num)]
def check(name,ok,basis='Accepted design record and explicit logical connections'):
 checks.append({'name':name,'status':'pass' if ok else 'fail','confidence':'high for record consistency only','basis':basis})
check('Unique component/function references',len(parts)==len(r['parts']))
check('All pins assigned or explicitly no-connect',all(n is not None or str(p) in x.get('intentional_unconnected',{}) for x in parts.values() for p,n in x['pins'].items()))
check('12mainPCBconnectorrecords',sum(x['kind']=='connector' for x in parts.values())==12)
check('Every header has contiguous project pin numbering',all(set(x['pins'])=={str(i) for i in range(1,len(x['pins'])+1)} for x in parts.values() if x['kind'] in ['connector','jumper']))
check('All named nets have at least two PCB terminals',all(len(x['members'])>=2 for x in r['nets'].values()))
check('FourpinUARTheader retained',len(parts['J103']['pins'])==len(m['uart_combined_connector']['pins'])==4)
check('UARTpowerandcommandsprojectorder',parts['J103']['pins']=={'1':'+5V_PC','2':'GND_PC','3':'DTR_N','4':'RTS_N'})
check('JP3selectsDTRorRTSonecommand',parts['JP3']['pins']=={'1':'DTR_N','2':'PTT_CMD_N','3':'RTS_N'} and m['uart_combined_connector']['shunts_allowed']==1)
check('Selector6positionswithtwoisolatedspares',len(parts['J107']['pins'])==len(m['panel_selector_harness']['pins'])==6 and pin('J107',3) is None and pin('J107',5) is None)
check('J106restored3pinsandcorrectLEDnets',parts['J106']['pins']=={'1':'GND_PC','2':'POWER_LED_A','3':'PTT_LED_A'} and len(m['panel_LED_connector']['pins'])==3)
check('BatteryinputfunctionalBATplusBATminus',parts['J112']['pins']=={'1':'BAT_RADIO','2':'GND_RADIO'})
check('Panelresistors10koptical270',all(parts[x]['ohm']==10000 for x in ['R_POWER_LED','R_PTT_LED']) and parts['R_LED']['ohm']==270)
check('ActiveLOWvaluesmatchmanifest', all(parts[ref]['ohm']==m['ptt_concept']['resistors_ohm'][native] for ref,native in [('R_UART_SINK','R110'),('R_REF_BOTTOM','R111'),('R117','R117'),('R118','R118'),('R119','R119'),('R120','R120')]))
check('Radioresistorsretained',parts['R_RADIO_BASE']['ohm']==2200 and parts['R_RADIO_BE']['ohm']==10000)
check('TwoPCtransistorsplusradioNPN',sum(x['kind']=='transistor' for x in parts.values())==3 and parts['Q_PC']['value']=='BC557B' and parts['Q3']['value']=='BC547B')
check('BC547BreferenceterminalsCBE',parts['Q3']['pin_functions']=={'1':'C','2':'B','3':'E'},'onsemiBC546/D p1; actual package/footprint remains unqualified')
check('P2N2222AGreferenceterminalsCBE',parts['Q_RAD']['pin_functions']=={'1':'C','2':'B','3':'E'},'onsemiP2N2222A/D p1; cached manufacturer review; no generic part equivalence claim')
check('4N35correctdomainsandunusedbase',parts['U_OPTO']['pins']=={'1':'OPTO_A','2':'GND_PC','3':None,'4':'OPTO_E','5':'BAT_RADIO','6':None},'EverlightDPC0000045Rev7 p1 and retained circuit record')
check('RadioNPNcollectoronlytoPTToutput',pin('Q_RAD',1)==pin('J104',2)=='PTT_OUT' and pin('Q_RAD',3)==pin('J104',3)=='GND_RADIO')
check('Radiobatterydecouplingacrosscell',parts['C_RADIO']['pins']=={'1':'BAT_RADIO','2':'GND_RADIO'} and parts['C_RADIO']['capacitance_F']==100e-9)
check('TXfrontpotsharesallthreeonboardnodes',parts['RV1']['pins']==parts['J1']['pins']=={'1':'GND_PC','2':'TX_DRIVE','3':'TX_MONO'})
check('RXfrontpotsharesallthreeonboardnodes',parts['RV2']['pins']==parts['J2']['pins']=={'1':'GND_PC','2':'RX_WIPER','3':'RX_SECONDARY'})
check('SeparateL/Rcapsandmixingresistors',pin('C101',1)==pin('J101',1) and pin('C102',1)==pin('J101',2) and pin('C101',2)==pin('R1',1) and pin('C102',2)==pin('R2',1) and pin('R1',2)==pin('R2',2)=='TX_MONO' and pin('J101',1)!=pin('J101',2))
check('T1projectwindingassignment',parts['T1']['pins']=={'1':'TX_DRIVE','4':'GND_PC','5':'TX_ISO_RAW','8':'GND_RADIO'},'Accepted project connection; manufacturer bottom-view footprint still requires physical mapping')
check('T2projectwindingassignment',parts['T2']['pins']=={'1':'RX_TPRI_P','4':'RX_PAD_N','5':'RX_SECONDARY','8':'GND_PC'},'Retained RX record: floating radio winding1-4; PC winding5-8')
check('TXDCblockandRFreturnaftercapacitor',pin('T1',5)==pin('R3',1) and pin('R3',2)==pin('C1',1) and pin('C1',2)==pin('C3',1)==pin('J104',1) and pin('C3',2)=='GND_RADIO')
check('RXDCblockandRFreturnaftercapacitor',pin('RV2',2)==pin('R6',1) and pin('R6',2)==pin('C2',1) and pin('C2',2)==pin('C4',1)==pin('J102',1) and pin('C4',2)=='GND_PC')
check('TXterminationacrosssecondary',set(parts['R101']['pins'].values())=={pin('T1',5),pin('T1',8)} and parts['R101']['ohm']==680)
check('RXterminationacrosssecondary',set(parts['R5']['pins'].values())=={pin('T2',5),pin('T2',8)} and parts['R5']['ohm']==680)
check('Threebipolar10uFDCblocks',all(parts[x]['capacitance_F']==10e-6 and parts[x]['voltage_rating_V_min']>=25 and 'Bipolar' in parts[x]['construction'] for x in ['C1','C2','C103']))
# Passive/semiconductor terminals stay in their proper domain. Transformers and optocoupler are the deliberate barriers.
for x in parts.values():
 if x['kind'] in ['resistor','capacitor','potentiometer','wire_link','transistor']:
  domains={r['nets'][net]['domain'] for net in x['pins'].values() if net}
  check(x['reference']+' staysinsideonegrounddomain',len(domains)==1)
check('FloatingSPKterminalsarenotPCBradiorground',all(r['nets'][pin('J105',i)]['domain']=='RX_FLOATING' for i in [1,2]))
check('CATVBUSseparatefromUART5V',pin('J110',1)==pin('J111',1)=='CAT_VBUS' and pin('J110',1)!=pin('J103',1))
check('CATDminusandgroundcontinuous',pin('J110',2)==pin('J111',2)=='CAT_DMINUS' and pin('J110',4)==pin('J111',4)=='GND_PC')
check('CATshieldseparateoptionalcontinuity',pin('J110',5)==pin('J111',5)=='CAT_SHIELD' and pin('J110',5) not in ['GND_PC','GND_RADIO'])
check('CATDplusroutedthroughselector',pin('J110',3)==pin('J107',1) and pin('J111',3)==pin('J107',2) and pin('J110',3)!=pin('J111',3))
# Resistor graph for actual selected RX pad resistance. Includes unselected branches; they must not create a bypass.
ranges={'SENSITIVE':('1','2',0),'NORMAL':('3','4',1000),'STRONG':('5','6',4700)}
range_results=[]
for hdr,target,resrefs in [('JP1','RX_PAD_P',['R4','R9']),('JP2','RX_PAD_N',['R15','R16'])]:
 for name,(a,b,expected) in ranges.items():
  adj=defaultdict(list)
  for rr in resrefs:
   x=parts[rr];u,v=x['pins'].values();adj[u].append((v,x['ohm']));adj[v].append((u,x['ohm']))
  u,v=pin(hdr,a),pin(hdr,b);adj[u].append((v,0));adj[v].append((u,0))
  start=pin(hdr,1);heap=[(0,start)];seen={};actual=None
  while heap:
   dist,node=heapq.heappop(heap)
   if node in seen:continue
   seen[node]=dist
   if node==target:actual=dist;break
   for nxt,w in adj[node]:heapq.heappush(heap,(dist+w,nxt))
  range_results.append({'header':hdr,'range':name,'series_ohm':actual})
  check(hdr+' '+name+' selectedseriesresistance',actual==expected)
# No selected command may wire the DTR and RTS outputs together; check each allowed shunt plus none.
for selected,pair in [('DTR',(1,2)),('RTS',(2,3)),('NONE',None)]:
 edges=[]
 if pair:edges.append((pin('JP3',pair[0]),pin('JP3',pair[1])))
 adj=defaultdict(set)
 for a,b in edges:adj[a].add(b);adj[b].add(a)
 def reachable(a,b):
  seen=set();todo=[a]
  while todo:
   x=todo.pop()
   if x==b:return True
   if x in seen:continue
   seen.add(x);todo.extend(adj[x]-seen)
  return False
 check('JP3 '+selected+' doesnotjoinUARToutputs',not reachable('DTR_N','RTS_N'))
 check('JP3 '+selected+' reachesonlyselectedcommand',reachable('PTT_CMD_N','DTR_N')==(selected=='DTR') and reachable('PTT_CMD_N','RTS_N')==(selected=='RTS'))
# Conditional truth table, not an electrical simulation. Independently vary both outputs, even the unselected one.
def contact_graph(mode,select):
 adj=defaultdict(set)
 links=list(r['selector_closures'][mode])
 if select=='DTR':links.append(['JP3.1','JP3.2'])
 if select=='RTS':links.append(['JP3.2','JP3.3'])
 for aa,bb in links:
  ra,pa=aa.rsplit('.',1);rb,pb=bb.rsplit('.',1)
  na,nb=pin(ra,pa),pin(rb,pb);adj[na].add(nb);adj[nb].add(na)
 return adj

def has_path(adj,start,goal):
 seen=set();todo=[start]
 while todo:
  node=todo.pop()
  if node==goal:return True
  if node in seen:continue
  seen.add(node);todo.extend(adj[node]-seen)
 return False

states=[]
for mode,usb,battery,select,dtr,rts in product(['CAT','PTT','OFF'],[False,True],[False,True],['DTR','RTS','NONE'],[False,True],[False,True]):
 adj=contact_graph(mode,select)
 commanded=any(asserted and has_path(adj,pin('J103',p),pin('R_UART_SINK',1)) for p,asserted in [(3,dtr),(4,rts)])
 permission=has_path(adj,pin('Q_PC',1),pin('R_LED',1))
 optical=bool(usb and commanded and permission)
 red=bool(usb and commanded and has_path(adj,pin('Q_PC',1),pin('R_PTT_LED',1)))
 cat=has_path(adj,pin('J110',3),pin('J111',3))
 green=bool(usb and pin('J106',1)==pin('J103',2)=='GND_PC' and pin('R_POWER_LED',1)=='+5V_PC')
 expected_assertion=dtr if select=='DTR' else rts if select=='RTS' else False
 ideal_red=bool(usb and mode=='PTT' and expected_assertion)
 states.append({'mode':mode,'USB_power':usb,'battery_power':battery,'JP3_selection':select,'DTR_asserted':dtr,'RTS_asserted':rts,'green_POWER_expected':green,'red_PTT_expected':red,'opto_LED_expected':optical,'radio_HW_PTT_expected_if_drive_qualified':bool(optical and battery),'CAT_Dplus_contact_expected_closed':cat,'connection_graph_matches_required_mode':red==ideal_red and optical==ideal_red and cat==(mode=='CAT') and green==usb})
check('Contactgraphagreeswithrequiredmodesforall144cases',all(s['connection_graph_matches_required_mode'] for s in states),'Actual consolidated connector endpoints and switch/jumper closures; ideal qualified analog switching only')
check('144conditionalmodeselectionpowercases',len(states)==144)
check('CATorOFFneverenablehardwareLEDpath',all(not s['red_PTT_expected'] and not s['opto_LED_expected'] for s in states if s['mode']!='PTT'))
check('GreenPOWERindependentofselectorandbattery',all(s['green_POWER_expected']==s['USB_power'] for s in states))
check('NoPTTassertionfromunselectedcommand',all(not s['red_PTT_expected'] for s in states if s['JP3_selection']=='NONE' or (s['JP3_selection']=='DTR' and not s['DTR_asserted']) or (s['JP3_selection']=='RTS' and not s['RTS_asserted'])))
check('JP4normallyopenand2k2loadretained',r['default_setup']['JP4']=='OPEN' and parts['JP4']['pins']=={'1':'MIC_PC','2':'RX_BIAS_LOAD'} and parts['R144']['pins']=={'1':'RX_BIAS_LOAD','2':'GND_PC'} and parts['R144']['ohm']==2200)
# Electrical current/threshold analysis is source-linked ngspice + conservative arithmetic, not this ideal contact graph.
curr={'analysis':'hardware/checks/active_low_ptt.json','breakdown':'17_USB_SIDE_LOAD_CHECK.md'}
check('CommonbaseinputandPNPhighside',pin('Q_PC',3)==pin('R118',1)=='+5V_PC' and pin('Q_PC',2)==pin('R119',2)==pin('R118',2) and pin('Q3',1)==pin('R119',1) and pin('Q3',3)==pin('R_UART_SINK',2))
check('ReferenceandopenOFFbias',pin('Q3',2)==pin('R117',2)==pin('R_REF_BOTTOM',1)==pin('C111',1)==pin('R120',2) and pin('R120',1)==pin('JP3',2) and pin('R_REF_BOTTOM',2)==pin('C111',2)=='GND_PC')
check('Opticalpositivefeedgatedandcathodegrounded',pin('R_LED',1)==pin('J107',6)==pin('R_PTT_LED',1)=='HW_LED_FEED' and pin('U_OPTO',2)=='GND_PC')
check('NormalDTRRTSnoinversionorhighdriverequired',not r['FT232RL_configuration']['Invert_DTR'] and not r['FT232RL_configuration']['Invert_RTS'] and not r['FT232RL_configuration']['High_Current_IOs_required'])
check('Obsoletebypasslinksremoved',not any(x['kind']=='wire_link' for x in parts.values()) and 'bypass_experiment' not in r)
check('NoextraPCsideUSBsocketorchargeradded',not any(x['kind'] in ['USB_socket','charger','regulator','relay'] for x in parts.values()))
# User explicitly requested removal of superseded CAD and archives.
check('OnlycurrentA4CADretained',(root/'hardware/digi_box.kicad_sch').exists() and not (root/'hardware/current_A4').exists() and not (root/'hardware/archive').exists(),'User-authorized obsolete CAD cleanup; current source/CAD checks remain separate')
summary={'date':'2026-12-01','scope':'Current PCB concept consistency; not physical/electrical/fabrication qualification','checks_total':len(checks),'checks_passed':sum(x['status']=='pass' for x in checks),'checks_failed':sum(x['status']=='fail' for x in checks),'component_function_records':len(parts),'PCB_positions_excluding_wire_links':len(parts),'connector_count':12,'jumper_header_count':4,'nets':len(r['nets']),'pins_total':sum(len(x['pins']) for x in parts.values()),'intentional_NC_pins':sum(v is None for x in parts.values() for v in x['pins'].values()),'conditional_cases':len(states),'current_mA':curr,'superseded_CAD_removed':True,'tools_in_PATH':{k:shutil.which(k) for k in ['ngspice','ltspice','xyce','kicad-cli']},'electrical_qualification_passed':False,'fabrication_released':False,'checks':checks,'RX_range_paths':range_results,'truth_table_assumptions':['Correctphysicalswitchcontacts andvalidJP3shunt','NormalactiveLOWDTR/RTS,loadedHIGHidle/LOWasserted','AdequatePCNPN/PNP/4N35/radioNPNdrive','NoUSBstartup/suspend/transient/RFmodel','CATTXlatchandindependentradiocontrolsnotmodeled']}
(here/'checks.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n');(here/'mode_cases.json').write_text(json.dumps(states,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k not in ['checks','truth_table_assumptions','RX_range_paths']},indent=2))
if summary['checks_failed']:raise SystemExit('Connection record checks failed')
