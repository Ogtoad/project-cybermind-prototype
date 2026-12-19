s=open('afe32.py').read().splitlines()
exec('\n'.join(s[:37]+s[92:102]+s[105:119]).replace("root.append(['lib_symbols',*libs.values()])",""))
pinmaps={}
for key in ['Connector_Generic:Conn_02x09_Odd_Even','Connector_Generic:Conn_01x04','Device:R','Device:C','Connector:TestPoint']:
 pinmaps[key]=loadlib(key)
print([(k,len(v),v.get('1')) for k,v in pinmaps.items()])
def init(name,title,w,h):
 global p,project,root,rootuuid,expected_root,loc,expected
 p=pathlib.Path('RevH')/name;project='H-'+name;rootuuid=uid();expected_root=[];loc={};expected=[]
 root=['kicad_sch',make('(version 20250114)'),make('(generator "afe32")'),make('(generator_version "1.0")'),make(f'(uuid "{rootuuid}")'),make('(paper "A2")'),make(f'(title_block (title "{title}") (date "2026-12-17") (rev "H0") (company "Axle AB | simulator only"))'),['lib_symbols',*[libs[k] for k in pinmaps]]]
 root.extend([text(12,13,title,2.7,True),text(12,20,'ENGINEERING REVIEW   /   PHANTOM ONLY   /   NO BODY CONTACT',1.65,True)])
 (p/(project+'.kicad_pro')).write_text(pathlib.Path('RevG/afe32-bench-revG.kicad_pro').read_text())
 loc['size']=(w,h)
def component(r,value,x,y,coords,nets):
 kind=r[0]
 if kind=='J':
  z='2x09' if len(nets)==18 else '1x04'
  k='Connector_Generic:Conn_'+('02x09_Odd_Even' if len(nets)==18 else '01x04')
  fp=f'Connector_PinHeader_2.54mm:PinHeader_{z}_P2.54mm_Vertical'
 elif kind=='T':
  k='Connector:TestPoint';fp='TestPoint:TestPoint_Pad_D4.0mm'
 else:
  k='Device:'+kind
  fp=('Capacitor' if kind=='C' else 'Resistor')+'_SMD:'+kind+'_0805_2012Metric'
 pins=add_symbol(k,r,value,x,y,fp,value)
 if kind in 'RC':
  for a,b in [('Reference',-1),('Value',1)]:get(prop(root[-1],a),'at')[1:3]=pt(x+6,y+b).split()
 loc[r]=coords
 for i,n in enumerate(nets,1):
  xx,yy=pins[str(i)][:2]
  if n=='NC':root.append(make(f'(no_connect (at {pt(xx,yy)}) (uuid "{uid()}"))'))
  else:connect(r,pins,i,n,10 if kind=='J' else 3)
  expected.append([r,i,n])
def save():
 write(p/(project+'.kicad_sch'),root)
 (p/'layout.json').write_text(json.dumps(loc,indent=1))
 with open(p/'connections.csv','w') as f:csv.writer(f).writerows([['Ref','Pin','Signal']]+expected)
init('fixture','H1    /    Differential microvolt attenuator and impedance bank',78,92)
root.extend([text(12,29,'J1    /    External source',1.65,True),text(12,55,'P and N are complementary about VCM.',1.35),text(12,60,'Supply a stiff 2.5 V VCM relative to GND.',1.35),text(12,65,'Never drive an unpowered receiver.',1.35),text(12,70,'No galvanic isolation on this board.',1.35),text(12,84,'J2    /    One receiver bank',1.65,True),text(12,119,'Odd = positive    /    Even = negative',1.35),text(12,124,'17 and 18 are ground.',1.35),text(12,143,'Scale    /    Open circuit',1.65,True),text(12,151,'10k / 100 cascaded twice per leg.',1.35),text(12,156,'Differential gain = 1 / 10301.',1.35),text(12,161,'Thevenin resistance about 99 ohms per leg.',1.35),text(12,166,'Values exclude generator impedance.',1.35),text(12,171,'Verify loaded response before use.',1.35)])
component('J1','Source',33,42,(5,41,0),['DRV_P','DRV_N','VCM','GND'])
component('J2','AFE bank',33,101,(70,36,0),[f'CH{i}{t}' for i in range(1,9) for t in 'PN']+['GND','GND'])
cases=[('0','0'),('1k','1k'),('4k99','4k99'),('10k','10k'),('4k99','10k'),('100n','100n'),('10n','10n'),('100n','10n')]
for j,(a,b) in enumerate(cases):
 x=98+(j%2)*174;y=32+70*(j//2)
 root.append(text(x-8,y,f'0{j+1}    /    '+(a+'  |  '+b if j<5 else '1k + (9k09 parallel C)    /    '+a+'  |  '+b),1.6,True))
 for k,t in enumerate('PN'):
  h=j*2+k;num=10*(h+1);yy=y+13+25*k;v=11+4.5*h
  m=f'M{j+1}{t}';s=f'S{j+1}{t}';out=f'CH{j+1}{t}';z=f'Z{j+1}{t}'
  chain=[('10k','DRV_'+t,m),('100',m,'VCM'),('10k',m,s),('100',s,'VCM'),((a,b)[k] if j<5 else '1k',s,out if j<5 else z)]
  if j>=5:chain.extend([('9k09',z,out),((a,b)[k],z,out)])
  for i,(val,n1,n2) in enumerate(chain):
   component(('C' if i==6 else 'R')+str(num+i),val,x+21*i,yy,([17,23,30,36,44,52,59][i],v,0),[n1,n2])
save()
init('array','H2    /    32-site spinal field phantom    /    Common reference',84,106)
root.extend([text(12,30,'FRONT VIEW    /    Four columns at 10 mm pitch, channels numbered down each column',1.7,True),text(12,36,'One shared reference pad. Contact only a biased laboratory phantom. Receiver ground pins omitted.',1.4)])
mapping=[]
for j in range(4):
 x=42+j*106
 component('J'+str(j+1),'Column '+str(j+1),x,59,[(5,10,0),(5,67,0),(76,67,0),(76,10,0)][j],[n for i in range(8) for n in (f'S{1+8*j+i:02}','REF')]+['NC','NC'])
 for k in range(8):
  i=1+j*8+k;cx=27+j*10;cy=15+k*10
  component('TP'+str(i),f'Site {i:02}',x,85+23*k,(cx,cy,0),[f'S{i:02}'])
  mapping.append([i,j+1,k+1,cx,cy,f'J{j+1}',2*k+1,2*k+2,'TP33'])
component('TP33','Shared reference',42,277,(42,97,0),['REF'])
root.append(text(88,277,'TP33 is separate from digital ground. No direct ground on any input.',1.6))
save()
with open(p/'geometry.csv','w') as f:csv.writer(f).writerows([['channel','column','row','x_mm','y_mm','connector','plus','minus','reference']]+mapping)
