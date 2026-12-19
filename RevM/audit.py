"""Use /usr/bin/python3 with KiCad 10 pcbnew. Run export.sh before audit."""
import pcbnew as k, csv,xml.etree.ElementTree as ET,math,json,re,itertools
from collections import Counter,defaultdict
from pathlib import Path
if not __debug__:raise SystemExit('Run with assertions enabled')
def write(file,names,rows):
 with open(file,'w') as f:
  w=csv.writer(f,lineterminator='\n'); w.writerow(names.split());w.writerows(rows)
def read(file):return list(csv.DictReader(open(file)))
def xy(p):return round(p.x/1e6,6),round(p.y/1e6,6)
def netmap(path):
 return {(j.get('ref'),int(j.get('pin'))):n.get('name').lstrip('/') for n in ET.parse(path).findall('nets/net') for j in n.findall('node')}
def drill(file):
 hits=[];tools={}
 for line in file.read_text().splitlines():
  if m:=re.match(r'(T\d+)C([.\d]+)',line):tools[m[1]]=float(m[2])
  elif line in tools:diam=tools[line]
  elif m:=re.fullmatch(r'X([-.\d]+)Y([-.\d]+)',line):
   hits.append((round(float(m[1]),4),round(-float(m[2]),4),diam))
 return Counter(hits)
g=netmap('build/guard.xml');r=netmap('build/receiver.xml')
ref=netmap('../RevJ2/nets.xml')
assert r==ref
for row in read('guard/pins.csv'):
 n=g[row['ref'],int(row['pin'])]
 assert (row['net']==n or (row['net']=='NC' and n.startswith('unconnected-'))),(row,n)
for u in range(1,7):
 assert [g[f'U{u}',i] for i in [1,8,15,16]]==['GND','GND','DISABLE','CTRL3']
for u in range(7,10):
 assert [g[f'U{u}',i] for i in (1,2,3,5,6)]==['CLEAR_N','GND','ALLOW' if u==9 else 'CTRL3','SENSE'+str(u-6),'CTRL3']
assert [g['U10',i] for i in range(1,9)]=='ARM CTRL3 DISABLE GND ACTIVE CLEAR_N CTRL3 CTRL3'.split()
assert [r['C3',1],r['C6',1],r['C3',2],r['C6',2]]==['A5V','D3V3','GND','GND']
assert [g['J1',i] for i in (2,23,24)]==['ALLOW','ARM','ACTIVE']
for j,p in [('J1',15),('J2',3)]:assert g[j,p]=='CTRL3'
pmap={};length=defaultdict(float);pads=[];fit=[];links=[]
for name,expected,vcount in [('receiver',552,1087),('guard',38,108)]:
 d=Path(name);board=k.LoadBoard(str(next(d.glob('*.kicad_pcb'))))
 assert board.GetCopperLayerCount()==6
 xml=ET.parse('build/'+name+'.xml'); nets=r if name=='receiver' else g
 omit={'J9','J10'} if name=='receiver' else set()
 assert {c.get('ref') for c in xml.findall("components/comp") if c.find("property[@name='dnp']") is not None}==omit
 bom={ref:(row.get('Candidate_MPN',row.get('Candidate MPN')),row['Footprint']) for row in read(d/'bom.csv') for ref in row['References'].split()}
 pos={row['Ref']:row for row in read(d/'all_positions.csv')}
 pnp={row['Ref']:row for row in read(d/'pick_place.csv')}
 assert set(bom)==set(pos) and len(pos)==expected
 pth=[];npth=[];smd=set();seen=set()
 for fp in board.GetFootprints():
  ref=fp.GetReference()
  if not ref.startswith('H'):
   seen.add(ref);row=pos[ref];x,y=xy(fp.GetPosition())
   assert math.dist((x,y),(float(row['PosX']),-float(row['PosY'])))<.00001
   assert abs((fp.GetOrientationDegrees()-float(row['Rot'])+180)%360-180)<.001
   assert str(fp.GetFPID().GetLibNickname())+':'+row['Package']==bom[ref][1]
   assert fp.IsDNP()==(ref in omit)
   mount='SMD' if all(not p.GetDrillSize().x for p in fp.Pads()) else 'THT'
   if mount=='SMD':smd.add(ref)
   face='underside' if name=='guard' and ref in ['J5','J7'] else 'top'
   fit.append((name,ref,bom[ref][0],bom[ref][1],mount,face,'OMIT' if ref in omit else 'FIT',x,y,row['Rot']))
  for pad in fp.Pads():
   x,y=xy(pad.GetPosition());hole=pad.GetDrillSize().x/1e6
   if hole:
    dest=npth if pad.GetAttribute()==k.PAD_ATTRIB_NPTH else pth
    dest.append((x,y,hole))
   if ref.startswith('H'):continue
   pin=int(pad.GetNumber());net=pad.GetNetname().lstrip('/')
   assert net==nets[ref,pin],(ref,pin,net,nets[ref,pin])
   pmap[name,ref,pin]=(x,y)
   pads.append([name,ref,pin,net,x,y,hole,*xy(pad.GetSize())])
 assert seen==set(pos) and smd==set(pnp) and all(pos[a]==pnp[a] for a in smd)
 vias=[]
 for t in board.GetTracks():
  if isinstance(t,k.PCB_VIA):
   x,y=xy(t.GetPosition());vias.append((x,y,t.GetDrillValue()/1e6))
   assert t.GetWidth(k.F_Cu)>=550000
  else:
   length[name,t.GetNetname().lstrip('/')]+=t.GetLength()/1e6
   assert t.GetWidth()>=160000
 assert len(vias)==vcount
 cam=d/'CAM-review'
 for suffix,hits in [('PTH',pth+vias),('NPTH',npth)]:
  a=drill(next(cam.glob('*-'+suffix+'.drl')));b=Counter(hits)
  # Excellon output rounds XY to micrometres.
  assert sum(a.values())==sum(b.values())
  remaining=list(b.elements())
  for x,y,h in a.elements():
   z=min((e for e in remaining if e[2]==h),key=lambda e:max(abs(x-e[0]),abs(y-e[1])))
   assert max(abs(x-z[0]),abs(y-z[1]))<=.00051,(x,y,z)
   remaining.remove(z)
 job=json.load(open(next(cam.glob('*gbrjob'))))
 info=job['GeneralSpecs']
 assert info['LayerNumber']==6 and info['BoardThickness']==1.6 and info['ProjectId']['Revision']=='M'
 assert [t['Thickness'] for t in job['MaterialStackup'] if 'Thickness' in t]==[.01,.035,.1,.035,.18,.035,.83,.035,.18,.035,.1,.035,.01]
 files=job['FilesAttributes'];assert len(files)==11
 for f in files:
  s=(cam/f['Path']).read_text();assert s.strip().endswith('M02*') and '%MOMM*%' in s
 assert 'ERC messages: 0' in Path('checks/'+name+'.erc').read_text()
 drc=Path('checks/'+name+'.drc').read_text()
 assert all(i in drc for i in ['0 DRC violations','0 unconnected pads','0 Footprint errors'])
 print(name,expected,'positions',len(smd),'SMD',len(pth),'PTH pads',len(vias),'vias',len(npth),'NPTH, 11 Gerbers')
for row in read('../RevJ2/sockets.csv'):
 j=row['Socket'];i=int(row['Position']);host='J1' if j=='J5' else 'J2'
 x,y=pmap['guard',j,i];a,b=pmap['guard',host,i]
 assert math.dist((x+48.98,y),pmap['receiver',j,i])<.001 and math.dist((x+5.08,y),(a,b))<.001
 if g[j,i].startswith('B_'):
  sig=row['Signal'];assert 'B_'+sig==g[j,i] and 'H_'+sig==g[host,i] and r[j,i]==sig
  matches=[(u,h,t) for u in range(1,7) for h,t in [(2,4),(5,7),(11,9),(14,12)] if g[f'U{u}',h]==g[host,i] and g[f'U{u}',t]==g[j,i]]
  assert len(matches)==1
  u,h,t=matches[0]
  links.append([row['Module pin'],sig,host,i,'U'+str(u),h,t,j,i,round(length['guard',g[host,i]]+length['guard',g[j,i]],3),round(length['receiver',sig],3)])
assert len(links)==22
for j in ['J1','J2','J3','J4','J8','J11']:
 for i in range(1,21):
  x,y=pmap['receiver',j,i]
  assert abs(x+14-(21 if j in ['J1','J3','J8'] else 171))<3 and abs((y-33+33)%66-33)<12
  if i in (17,18):assert r[j,i]=='GND'
  if i>18:assert r[j,i].startswith('unconnected-')
write('checks/paths.csv','gpio net top pin mux source drain bottom mate guard_mm receiver_total_mm',links)
write('checks/pads.csv','board ref pin net x_mm y_mm drill_mm local_width_mm local_height_mm',sorted(pads))
write('assembly.csv','board ref MPN footprint process face action x_mm y_down_mm rotation_deg',sorted(fit))
print('All 48 stack pins aligned. All 22 guarded paths matched. Receiver net identity preserved.')
# Check the actual mating pad pattern and generate explicit fitted procurement quantities.
for name,j in [('guard','J1'),('guard','J2'),('guard','J5'),('guard','J7'),('receiver','J5'),('receiver','J7')]:
 x,y=pmap[name,j,1]
 for i in range(24):assert math.dist(pmap[name,j,i+1],(x,y+i*2.54))<.001
for j in ('J1','J2','J3','J4','J8','J11'):
 x,y=pmap['receiver',j,1];sign=-1 if x<80 else 1
 for i in range(20):
  assert math.dist(pmap['receiver',j,i+1],(x+sign*(i%2)*2.54,y+sign*(i//2)*2.54))<.001
for x in read('../RevJ2/harness.csv'):
 if int(x['pin'])<=16:
  ch=int(x['channel']);bank=(ch-1)//8+1
  assert r[x['receiver'],int(x['pin'])]==r['R'+str(bank*100+19+int(x['pin'])),1]
  assert x['polarity']==('P' if int(x['pin'])%2 else 'N')
for name in ['receiver','guard']:
 groups=defaultdict(list)
 for b,ref,mpn,fp,proc,face,action,*_ in fit:
  if b==name and action=='FIT':groups[mpn,fp,proc,face].append(ref)
 write(name+'/fit_bom.csv','candidate_MPN footprint process insertion_face count references',
       [(*key,len(v),' '.join(sorted(v))) for key,v in groups.items()])
 assert sum(map(len,groups.values()))==(550 if name=='receiver' else 38)
print('Stack and loom pitch, polarity and pad order checked. Fitted populations 550 + 38.')
