import csv,xml.etree.ElementTree as ET
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
root=ET.parse('nets.xml')
actual={}
for net in root.findall('nets/net'):
 for p in net.findall('node'):
  key=p.get('ref'),p.get('pin')
  assert key not in actual
  n=net.get('name')
  if n.startswith('unconnected-'):
   assert len(net)==1
   n='NC'
  actual[key]=n
expected={}
for i,title in enumerate(['ESG 01-08','ESG 09-16','EEG 17-24','EMG 25-30 / ECG 31-32'],1):
 for r,p,n in list(csv.reader(open('revB.csv')))[1:]:
  if r in ['J2','J3']:continue
  ref=r[0]+str(i if r[0] in 'UJ' else i*100+int(r[1:]))
  if n in ['MOSI','MISO','SCLK']:n+='_'+('A' if i<=2 else 'B')
  elif n in ['CS_N','DRDY_N']:n=n.replace('_',str(i)+'_')
  elif n.startswith(('CH','VCAP','VREF','GPIO','CLKSEL')):n=f'ADC {i} - {title}/'+n
  if n=='MCLK':n='CLK'+str(i)
  if r=='J1':n=n.replace('/CH','/IN')
  expected[ref,p]='/'+n if n!='NC' else n
 for j in range(16):
  pre=f'/ADC {i} - {title}/'
  suf=str(j//2+1)+'_'+'PN'[j%2]
  a,b,c=[pre+t+suf for t in ('IN','K','CH')]
  k=i*100+20+j
  for r,ns in [('R'+str(k),[a,b]),('D'+str(k),['/GND','/A5V',b]),('R'+str(k+20),[b,c])]:
   for pin,name in enumerate(ns,1):expected[r,str(pin)]=name
  expected['C'+str(i*100+20+j//2),str(j%2+1)]=c
for r,nets in [('J6','Power/VIN7 GND'),('Y1','D3V3 GND XO D3V3'),('U7','GND XO B1 GND XO B2 GND B3 XO GND B4 XO GND D3V3'),('C7','D3V3 GND'),('C8','D3V3 GND'),*[(f'R{i}',f'B{i} CLK{i}') for i in range(1,5)]]:
 for p,n in enumerate(nets.split(),1):expected[r,str(p)]='/'+n
for i,out in enumerate(['A5V','D3V3']):
 by='Power/BYP'+str(5+i)
 for ref,names in [('U'+str(5+i),[out,out,'GND',by,'Power/VIN7','GND','GND','Power/VIN7']),('C'+str(1+3*i),['Power/VIN7','GND']),('C'+str(2+3*i),[out,by]),('C'+str(3+3*i),[out,'GND'])]:
  for pin,net in enumerate(names,1):expected[ref,str(pin)]='/'+net
for ref,values in [('J5','GND NC MISO_B START RESET_N PWDN_N CS1_N CS2_N DRDY1_N DRDY2_N CS3_N CS4_N MOSI_A MISO_A NC NC NC MOSI_B SCLK_B NC NC NC NC NC'),('J7','NC GND NC NC NC NC NC NC NC NC NC DRDY4_N DRDY3_N SCLK_A GND NC NC NC NC NC NC NC NC NC')]:
 for pin,n in enumerate(values.split(),1):expected[ref,str(pin)]='/'+n if n!='NC' else n
assert len(expected)==1180
assert actual==expected,[(k,expected.get(k),actual.get(k)) for k in set(expected)|set(actual) if expected.get(k)!=actual.get(k)][:10]
print('PASS | 1180 pin assignments including 256 converter pins and all 32 input pairs')
print('PASS | buffered clocks and START, dual SPI, four chip selects and four DRDY lines')
assert len(root.findall('components/comp'))==367
print('PASS | 367 physical components')
