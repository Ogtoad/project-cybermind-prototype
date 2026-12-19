"""Audit the saved KiCad 10 board, placement and CAM exports with Python 3."""
from pathlib import Path
import math,csv,os,re,json,collections
os.chdir(Path(__file__).parent)
if not __debug__: raise RuntimeError('Assertions required')
pcb=Path('cad/AFE48-J2.kicad_pcb').read_text()
nets=collections.defaultdict(list);vias=collections.Counter()
for typ,body in re.findall(r'\n\t\((segment|via)\n(.*?)\n\t\)',pcb,re.S):
 def field(k):return re.search(r'\('+k+r' (.*?)\)',body)[1].strip('"')
 name=field('net')
 if typ=='via':
  vias[name]+=1
  assert float(field('drill'))==.3 and float(field('size'))==.55
 else:
  a,b=[list(map(float,field(k).split())) for k in ['start','end']]
  nets[name].append((math.dist(a,b),float(field('width')),field('layer')))
assert sum(vias.values())==1081 and sum(map(len,nets.values()))==3903
with open('copper.csv','w') as f:
 w=csv.writer(f);w.writerow(['net','sum_mm','vias','min_width_mm','max_width_mm','F_mm','In2_mm','B_mm','trace_only_mOhm_35um'])
 for n,segments in sorted(nets.items()):
  length,width,layer=zip(*segments)
  w.writerow([n,round(sum(length),3),vias[n],min(width),max(width),*[round(sum(l for l,w,k in segments if k==plane),3) for plane in ['F.Cu','In2.Cu','B.Cu']],round(sum(l/w for l,w,k in segments)*.01724/.035,2)])
p={r['Ref']:r for r in csv.DictReader(open('placement.csv'))}
assert len(p)==552 and set(p)=={ref for r in csv.DictReader(open('bom.csv')) for ref in r['References'].split()}
with open('mechanical.csv','w') as f:
 w=csv.writer(f);w.writerow(['ref','anchor','X_mm_right','Y_mm_down','rotation_deg','package'])
 for i in range(1,12):
  r=p['J'+str(i)];w.writerow([r['Ref'],'pin 1',float(r['PosX']),-float(r['PosY']),float(r['Rot']),r['Package']])
 for i,(x,y) in enumerate([(4,4),(160,4),(4,194),(160,194)],1):w.writerow([f'H{i}','center',x,y,0,'2.7 NPTH'])
with open('harness.csv','w') as f:
 w=csv.writer(f);w.writerow(['receiver','pin','channel','polarity','role','wire'])
 a=list(csv.DictReader(open('channels.csv')))
 for port in ['J1','J2','J3','J4','J8','J11']:
  assert p[port]['Package']=='IDC-Header_2x10_P2.54mm_Vertical'
  group=[r for r in a if r['port']==port];assert len(group)==8
  for r in group:
   for leg in 'PN': w.writerow([port,r[leg],r['channel'],leg,r['role'],'straight through'])
  for pin in [17,18,19,20]: w.writerow([port,pin,"","GND" if pin<19 else "NC","receiver only","isolate at far end"])
cam=Path('CAM-review')
job=json.loads(next(cam.glob('*.gbrjob')).read_text())
assert job['GeneralSpecs']['LayerNumber']==6 and len(job['FilesAttributes'])==11
for row in job['FilesAttributes']:assert (cam/row['Path']).stat().st_size>100
assert len(list(cam.glob('*.drl')))==2
npth=next(cam.glob('*NPTH.drl')).read_text()
assert 'T1C2.700' in npth and set(re.findall('^X(.*)Y(.*)$',npth,re.M))=={(str(float(x)),str(-float(y))) for x in [4,160] for y in [4,194]}
assert 'ERC messages: 0' in Path('erc.txt').read_text()
for t in ['0 DRC violations','0 unconnected pads','0 Footprint errors']:assert t in Path('drc.rpt').read_text()
print('KiCad report summaries clean. 552 placements match BOM. 3903 segments and 1081 vias. Six input headers, 11 Gerbers, two drill files and four mounting coordinates checked.')
v=collections.defaultdict(list)
for body in re.findall(r'\n\t\(via\n(.*?)\n\t\)',pcb,re.S):
 v[field('net')].append(list(map(float,field('at').split())))
ground=v['/GND'];distances=[]
with open('returns.csv','w') as f:
 w=csv.writer(f);w.writerow(['net','x_mm','y_mm','nearest_ground_via_mm'])
 for name,points in sorted(v.items()):
  if name.startswith(('/CLK','/SCLK','/B','/XO','/FAN','/START','/DRDY','/MISO','/MOSI','/CS','/OE_N','/RESET')):
   for pt in points:
    d=min(math.dist(pt,g) for g in ground);w.writerow([name,*pt,round(d,3)]);distances.append(d)
print(len(distances),'digital transitions checked. Maximum nearest GND via distance',round(max(distances),3),'mm. Over 3 mm',sum(d>3 for d in distances))
with open('si_screen.csv','w') as f:
 w=csv.writer(f);w.writerow(['net','total_mm','vias','delay_proxy_ns_6ps_mm','rise_time_screen_ns_6x_delay'])
 for n,z in sorted(nets.items()):
  if n.startswith(('/CLK','/B','/XO','/FAN','/START','/SCLK')):
   length=sum(l for l,wid,layer in z);w.writerow([n,round(length,3),vias[n],round(length*.006,4),round(length*.036,4)])
