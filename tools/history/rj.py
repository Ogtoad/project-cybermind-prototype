exec('\n'.join(open('genG.py').read().splitlines()[:2]))
h=pathlib.Path('RevH/receiver'); p=pathlib.Path('RevJ0/cad');project='AFE48-J0'
old='afe32-bench-revG'
def read(f):return (h/f).read_text().replace(old,project).replace('G0','J0').replace('2026-12-17','2026-12-18')
(p/(project+'.kicad_pro')).write_text(read(old+'.kicad_pro'))
a=read(old+'.kicad_sch').replace('AFE32 / REV J0 — SYNCHRONIZED 32','AFE48 / REV J0 — SYNCHRONIZED 48').replace('32 differential','48 differential').replace('Four independent','Six independent').replace('each serves two converters','three ADCs per bus').replace('four 27','six 27')
root=parse(a);rootuuid=un(get(root,'uuid')[1]);expected_root=[]
get(root,'paper')[1]=q('A2')
sheets=[z for z in root if z[0]=='sheet']
(p/'Power.kicad_sch').write_text(read('Power.kicad_sch').replace('AFE32','AFE48'))
for i,z in enumerate(sheets[1:],1):
 f=prop(z,'Sheetfile');b=read(un(f[2]));n=f'ESG {i*8-7:02}-{i*8:02}'
 b=re.sub('AFE. / REV J0 .*? — ADS1299',f'AFE{i} / REV J0 — {n} — ADS1299',b)
 f[2]=q(f'AFE{i}_ESG.kicad_sch');prop(z,'Sheetname')[2]=q(f'ADC {i} - '+n)
 (p/un(f[2])).write_text(b)
def move(z,dx,dy):
 if isinstance(z,list):
  if z[0] in ('at','xy'):
   z[1]=str(round(float(z[1])+dx,4));z[2]=str(round(float(z[2])+dy,4))
  else:
   for item in z:move(item,dx,dy)
base=b
z=copy.deepcopy(sheets[-1]);prev=un(get(z,'uuid')[1]);uuids(z);new=un(get(z,'uuid')[1]);move(z,149.86,0)
prop(z,'Sheetname')[2]=q('ADC 5 - AUX 33-40');prop(z,'Sheetfile')[2]=q('AFE5_AUX.kicad_sch')
root.append(parse(dump(z).replace(prev,new).replace('(page "5")','(page "7")')))
for j in z:
 if j[0]!='pin':continue
 x,y=map(lambda a:round(float(a)/1.27),get(j,'at')[1:3]);n=un(j[1]);m={'MCLK':'CLK5','CS_N':'CS5_N','DRDY_N':'DRDY5_N','MISO':'MISO_B','SCLK':'SCLK_B','MOSI':'MOSI_B'}.get(n,n)
 t=x+(-14 if x==350 else 12)
 root.extend([wire((x,y),(t,y)),label(t,y,m)])
def ren(r):return {'U4':'U8','J4':'J8'}.get(r,re.sub('^([RCD])4(?=\d\d)',r'\g<1>5',r))
b=b.replace(prev,new).replace('AFE4 / REV J0 — ESG 25-32','AFE5 / REV J0 — AUX 33-40')
b=re.sub(r'"([RCD]4\d\d|U4|J4)"',lambda m:q(ren(m[1])),b)
b=re.sub(r'CH (\d\d) ',lambda m:'CH '+str(int(m[1])+8)+' ',b)
c=parse(b);uuids(c);write(p/'AFE5_AUX.kicad_sch',c)
b=base
z=copy.deepcopy(sheets[-1]);prev=un(get(z,'uuid')[1]);uuids(z);new=un(get(z,'uuid')[1]);move(z,149.86,114.3)
prop(z,'Sheetname')[2]=q('ADC 6 - EEG 41-48');prop(z,'Sheetfile')[2]=q('AFE6_EEG.kicad_sch')
root.append(parse(dump(z).replace(prev,new).replace('(page "5")','(page "8")')))
for j in z:
 if j[0]!='pin':continue
 x,y=map(lambda a:round(float(a)/1.27),get(j,'at')[1:3]);n=un(j[1]);m={'MCLK':'CLK6','CS_N':'CS6_N','DRDY_N':'DRDY6_N','MISO':'MISO_A','SCLK':'SCLK_A','MOSI':'MOSI_A'}.get(n,n)
 t=x+(-14 if x==350 else 12)
 root.extend([wire((x,y),(t,y)),label(t,y,m)])
def ren6(r):return {'U4':'U9','J4':'J11'}.get(r,re.sub('^([RCD])4(?=\d\d)',r'\g<1>6',r))
b=b.replace(prev,new).replace('AFE4 / REV J0 — ESG 25-32','AFE6 / REV J0 — EEG 41-48')
b=re.sub(r'"([RCD]4\d\d|U4|J4)"',lambda m:q(ren6(m[1])),b)
b=re.sub(r'CH (\d\d) ',lambda m:'CH '+str(int(m[1])+16)+' ',b)
c=parse(b);uuids(c);write(p/'AFE6_EEG.kicad_sch',c)
key='Connector_Generic:Conn_01x24';pinmaps[key]=loadlib(key)
maps={28:'CS6_N',29:'DRDY6_N',17:'CS5_N',20:'DRDY5_N',18:'SDA',19:'SCL',21:'TRIG_IN',22:'MARK_OUT',23:'DISPLAY_IN',24:'IMU_IRQ',25:'FORCE_RDY'}
with open('RevJ0/sockets.csv','w') as fp:
 w=csv.writer(fp);w.writerow(['Socket','Position','Module pin','Signal'])
 for ref,pos,pin,n in list(csv.reader(open(h/'sockets.csv')))[1:]:
  if pin.isnumeric() and int(pin) in maps:
   assert n=='NC';n=maps[int(pin)]
   x,y=(35 if ref=='J5' else 79),63
   pins={num:(round(x+dx,4),round(y+dy,4),a,n1,t) for num,(dx,dy,a,n1,t) in pinmaps[key].items()}
   root.remove(next(l for l in root if l[0]=='no_connect' and get(l,'at')[1:3]==pt(*pins[pos][:2]).split()))
   connect(ref,pins,pos,n,14)
  w.writerow([ref,pos,pin,n])
pinmaps['Device:R']=loadlib('Device:R')
pm=add_symbol('Device:R','R5','33',99,184,'Resistor_SMD:R_0603_1608Metric','Branch B4')
for i,n in enumerate(['B4','CLK5'],1):connect('R5',pm,i,n,3)
pm=add_symbol('Device:R','R6','33',120,184,'Resistor_SMD:R_0603_1608Metric','Branch B3')
for i,n in enumerate(['B3','CLK6'],1):connect('R6',pm,i,n,3)
root.append(text(350,271,'SPI A   /   J11 detachable EEG phantom',1.45,True))
for ref,x,nets in [('J9',350,['TRIG_IN','GND','MARK_OUT','GND','DISPLAY_IN','GND']),('J10',405,['SDA','SCL','GND','IMU_IRQ','FORCE_RDY','GND'])]:
 k='Connector_Generic:Conn_01x06'
 if k not in pinmaps:pinmaps[k]=loadlib(k);get(root,'lib_symbols').append(libs[k])
 pm=add_symbol(k,ref,'3V3 logic',x,66,'Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical','Bench only')
 for i,n in enumerate(nets,1):connect(ref,pm,i,n,15)
root.extend([text(330,29,'EVENTS    /    SENSOR BUS',1.8,True),text(330,34,'Bench logic only. External conditioning required.',1.4),text(330,88,'J10 requires external pull-ups to controller 3V3.',1.35),text(350,181,'SPI B   /   J8 independent differential pairs',1.4),text(12,203,'B3 and B4 split via R3/R6 and R4/R5. Verify clock skew and ringing.',1.4)])
for x,title,notes in [(14,"01   MODULE PORTS",["J1–J4    C01–C32, eight sites per bank","J8    AUX 01–08     J11    EEG 01–08","Odd pins P, even N through 16. Pins 17/18 GND.","Rev H2 adapter leaves both ground pins open.","Power off before changing any module."]),(155,"02   FRAME TIMING",["Common START and 2.048 MHz XO","Capture all six DRDY edges before reads.","A 1/2/6 and B 3/4/5. Store by bank.","125 us period at 8 kS/s. Check timing on scope.","Fault or lost block inhibits feedback."]),(295,"03   BENCH EVENTS",["J9  1 trigger in   3 marker out   5 display in","J9  2, 4, 6 ground. 3.3 V only.","J10  1 SDA   2 SCL   4 IMU IRQ   5 force ready","J10  3 and 6 ground. External sensor power.","No isolation. No stimulation or body contact."])]:
 root.append(text(x,287,title,2,True))
 for j,line in enumerate(notes):root.append(text(x,296+j*7,line,1.55))
write(p/(project+'.kicad_sch'),root)
with open('RevJ0/bom.csv','w') as of:
 w=csv.writer(of)
 for row in csv.reader(open(h/'bom.csv')):
  if row[3].isdigit():
   refs=row[4].split();refs+= [ren6(r) for r in refs if ren6(r)!=r]+[ren(r) for r in refs if ren(r)!=r]
   if 'R4' in refs:refs.extend(['R5','R6'])
   row[3:]=[len(refs),' '.join(refs)]
  w.writerow(row)
 w.writerow(['TBD','3V3 logic','Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical',2,'J9 J10'])
