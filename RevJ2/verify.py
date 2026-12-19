"""Run with python3 after exporting fresh KiCad XML. No dependencies."""
import csv,xml.etree.ElementTree as ET
from pathlib import Path
import os
os.chdir(Path(__file__).parent)
if not __debug__: raise RuntimeError("Enable assertions")
xml=ET.parse("nets.xml")
nets={(n.get('ref'),int(n.get('pin'))):g.get('name').lstrip('/') for g in xml.findall('nets/net') for n in g.findall('node')}
parts={n.get('ref'):n.findtext('footprint') for n in xml.findall('components/comp')}
bom={}
for mpn,value,fp,count,refs in list(csv.reader(open('bom.csv')))[1:]:
 assert len(refs.split())==int(count)
 for r in refs.split():
  assert r not in bom,r
  bom[r]=fp
assert parts.keys()==bom.keys(),parts.keys()^bom.keys()
for r in parts: assert parts[r]==bom[r],r
print(len(parts),'CAD references and footprints match BOM')
def check(r,i,n):assert nets[r,i]==n,(r,i,n,nets[r,i])
for ref,pos,pin,n in list(csv.reader(open('sockets.csv')))[1:]:
 if n!='NC':check(ref,int(pos),n)
 else:assert nets.get((ref,int(pos)),'unconnected').startswith('unconnected')
for j,signals in [(9,'TRIG_IN GND MARK_OUT GND DISPLAY_IN GND'),(10,'SDA SCL GND IMU_IRQ FORCE_RDY GND')]:
 for i,n in enumerate(signals.split(),1):check('J'+str(j),i,n)
geom=list(csv.DictReader(open('H2/geometry.csv')))
h2={(r,int(i)):n for r,i,n in list(csv.reader(open('H2/connections.csv')))[1:]}
roles=['left target','right target','left antagonist','right antagonist','left neck','right neck','ECG surrogate','witness','FC3','FCz','FC4','C3','Cz','C4','CP3','CP4']
with open('channels.csv','w') as f:
 w=csv.writer(f);w.writerow('channel,role,port,P,N,chip,local,SPI,x_mm,y_mm,reference'.split(','))
 for bank,d in enumerate([1,2,3,4,8,9],1):
  u,j='U'+str(d),'J'+str(11 if d==9 else d);bus='A' if bank in (1,2,6) else 'B'
  for pin,n in {34:'MOSI_'+bus,35:'PWDN_N',36:'RESET_N',37:f'CLK{bank}',38:'START',39:f'CS{bank}_N',40:'SCLK_'+bus,43:'MISO_'+bus,47:f'DRDY{bank}_N',52:nets[f'R{bank}01',1]}.items():check(u,pin,n)
  check(f'R{bank}01',2,'GND')
  check(f'R{bank}',1,'B'+str(bank));check(f'R{bank}',2,f'CLK{bank}')
  for pin in [17,18]:
   check(j,pin,'GND')
   if d<=4:assert h2[j,pin]=='NC'
  for k in range(8):
   ch=8*(bank-1)+k+1
   for leg in range(2):
    ix=2*k+leg;r='R'+str(bank*100+20+ix);s='R'+str(bank*100+40+ix)
    check(j,ix+1,nets[r,1]);check(r,2,nets[s,1]);check(s,2,nets[u,16-ix])
   loc=['','','independent']
   if ch<=32:
    g=geom[ch-1];assert int(g['channel'])==ch and g['connector']==j and h2[j,2*k+1]==f'S{ch:02}' and h2[j,2*k+2]=='REF'
    loc=[g['x_mm'],g['y_mm'],'H2 TP33']
   w.writerow([ch,'cervical' if ch<=32 else roles[ch-33],j,2*k+1,2*k+2,u,k+1,bus,*loc])
print('96 input legs traced through both series resistors. Six clock branches, controls, sockets, J9/J10 and H2 manifest checked.')
with open('timing.csv','w') as f:
 w=csv.writer(f);w.writerow(['sps','MHz','period_us','parallel_model_us','margin_us','bytes_per_second'])
 for fs in (2000,4000,8000):
  for mhz in (10,12,15):
   duration=3*(216/mhz+2.25+0.25+0.5)+10
   w.writerow([fs,mhz,1e6/fs,duration,round(1e6/fs-duration,3),fs*162])
   if mhz==15:assert duration<1e6/fs-4/2.048
print('Timing model passed at 15 MHz. No measured times.')
rows=list(csv.DictReader(open('channels.csv')))
assert len(rows)==48
assert [r['role'] for r in rows[40:]]=='FC3 FCz FC4 C3 Cz C4 CP3 CP4'.split()
assert all(r['port']=='J11' and r['chip']=='U9' and r['SPI']=='A' for r in rows[40:])
print('EEG map verified on J11')
for u,signals in [('U7','OE_N FAN B1 OE_N FAN B2 GND B3 FAN OE_N B4 FAN OE_N D3V3'),('U10','OE_N FAN B5 GND XO FAN GND B6 FAN OE_N - GND D3V3 D3V3'),('R7','D3V3 OE_N'),('R8','RUN GND'),('Q1','RUN GND OE_N'),('D1','Power/VIN7 Power/FUSED'),('F1','Power/RAW7 Power/FUSED'),('J6','Power/RAW7 GND'),('C9','D3V3 GND')]:
 for pin,n in enumerate(signals.split(),1):
  if n=='-':assert nets[u,pin].startswith('unconnected')
  else:check(u,pin,n)
for i,j in enumerate([1,2,3,4,8,11],1):
 for pin in (19,20):assert nets[f'J{j}',pin].startswith('unconnected')
 for index,name in [(7,f'CLK{i}'),(12,f'CS{i}_N')]:
  r=f'R{i}{index:02}';check(r,1,name);check(r,2,'GND')
for u in ('U5','U6'):
 for pin in [5,8]:check(u,pin,'Power/VIN7')
print('J2 fuse, diode polarity, digital startup pulls, gate driver, six separate source outputs and IDC spare pins verified.')
