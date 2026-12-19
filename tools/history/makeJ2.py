exec('\n'.join(open('genG.py').read().splitlines()[:2]))
h=pathlib.Path('RevJ1/cad');p=pathlib.Path('RevJ2/cad'); project='AFE48-J2';expected_root=[]
def read(f):return f.read_text().replace('AFE48-J1',project).replace('(rev "J1")','(rev "J2")').replace('REV J1','REV J2')
(p/(project+'.kicad_pro')).write_text(read(h/'AFE48-J1.kicad_pro'))
def use(k):
 pinmaps[k]=loadlib(k)
 if not any(z[1]==q(k) for z in get(root,'lib_symbols')[1:]):get(root,'lib_symbols').append(libs[k])
def nc(x,y):root.append(make(f'(no_connect (at {pt(x,y)}) (uuid "{uid()}"))'))
def part(k,r,v,x,y,fp,nets):
 use(k);pm=add_symbol(k,r,v,x,y,fp,v)
 for i,n in enumerate(nets,1):connect(r,pm,i,n,5)
for f in h.glob('AFE[1-6]_*.kicad_sch'):
 root=parse(read(f).replace('IDC-Header_2x09','IDC-Header_2x10').replace('(label "D3V3" (at 382.27 140.97','(label "GND" (at 382.27 140.97'))
 k='Connector_Generic:Conn_02x10_Odd_Even';use(k)
 s=next(z for z in root if z[0]=='symbol' and '02x09' in get(z,'lib_id')[1])
 get(s,'lib_id')[1]=q(k)
 for i,x in [(19,34),(20,44)]:s.append(make(f'(pin "{i}" (uuid "{uid()}"))'));nc(x,71)
 root.append(text(12,92,'19–20 open   /   17–18 GND',1.25))
 write(p/f.name,root)
root=parse(read(h/'AFE48-J1.kicad_sch').replace('Sequential reads of six','Parallel DMA target for six').replace('B3 and B4 split via R3/R6 and R4/R5. Verify clock skew and ringing.','One buffer per CLK. Keep RUN low through rail startup.').replace('B4" (at 125.73','B5" (at 125.73').replace('B3" (at 152.4','B6" (at 152.4').replace('Pins 17/18 GND.','17/18 GND, 19/20 open.'))
tid=rootuuid=un(get(root,'uuid')[1])
for obj in root[1:]:
 if obj[0]=='label' and obj[1]==q('XO') and get(obj,'at')[1]!='59.69':obj[1]=q('FAN')
for z in root[1:]:
 if z[0]=='label' and z[1]=='"GND"' and get(z,'at')[1:3] in [['68.58','181.61'],['68.58','196.85'],['114.3','201.93'],['114.3','186.69']]:z[1]=q('OE_N')
root.remove(next(z for z in root if z[0]=='no_connect' and get(z,'at')[1:3]==['39.37','105.41']))
root.extend([wire((31,83),(17,83)),label(17,83,'RUN')])
s=next(z for z in root if z[0]=='symbol' and prop(z,'Reference')[2]=='"U7"')
t=parse(dump(s).replace('"U7"','"U10"'));uuids(t)
for e in [t]+[z for z in t if z[0]=='property']:
 a=get(e,'at');a[1]=str(round(float(a[1])+139.7,3));a[2]=str(round(float(a[2])+129.54,3))
root.append(t)
for i,n in enumerate(['OE_N','FAN','B5','GND','XO','FAN','GND','B6','FAN','OE_N',None,'GND','D3V3','D3V3']):
 x=172 if i<7 else 192;y=245+4*min(i,13-i);X=x-8 if i<7 else x+8
 if n:root.extend([wire((x,y),(X,y)),label(X,y,n)])
 else:nc(x,y)
rf='Resistor_SMD:R_0603_1608Metric'
part('Device:C','C9','100nF',215,257,'Capacitor_SMD:C_0603_1608Metric',['D3V3','GND'])
part('Device:R','R7','12k',237,257,rf,['D3V3','OE_N'])
part('Device:R','R8','12k',259,257,rf,['RUN','GND'])
part('Transistor_FET:Q_NMOS_GSD','Q1','2N7002',286,257,'Package_TO_SOT_SMD:SOT-23',['RUN','GND','OE_N'])
root.append(text(155,225,'CLOCK 5 + 6   /   GPIO30 RUN   /   assert only after both rails settle',1.55,True))
write(p/(project+'.kicad_sch'),root)
root=parse(read(h/'Power.kicad_sch').replace('NO REVERSE-POLARITY PROTECTION','FUSED INPUT + SERIES SCHOTTKY').replace('label "VIN7" (at 21.59','label "RAW7" (at 21.59'))
rootuuid=tid+'/7910afa5-f643-4ad2-863b-550a2f81eb18'
part('Device:Fuse','F1','500mA',129,26,'Fuse:Fuse_0603_1608Metric',['RAW7','FUSED'])
part('Device:D_Schottky','D1','SS14',173,23,'Diode_SMD:D_SMA',['VIN7','FUSED'])
write(p/'Power.kicad_sch',root)
rows=list(csv.reader(open('RevJ1/bom.csv')))
for row in rows:
 if row[0]=='TBD-KEYED-18':row[0]='N2520-6002-RB';row[2]=row[2].replace('2x09','2x10')
 if row[0]=='TBD':row[0]='TSW-106-07-G-S'
 for v,e in [('100nF','C9'),('12k','R7 R8'),('SN74LVC125A','U10')]:
  if row[1]==v:row[4]+=' '+e;row[3]=len(row[4].split())
for r,v,mpn in [('Q1','2N7002','2N7002,215'),('F1','500mA','0467.500NR'),('D1','SS14','SS14')]:
 rows.append([mpn,v,{'Q1':'Package_TO_SOT_SMD:SOT-23','F1':'Fuse:Fuse_0603_1608Metric','D1':'Diode_SMD:D_SMA'}[r],1,r])
csv.writer(open('RevJ2/bom.csv','w')).writerows(rows)
