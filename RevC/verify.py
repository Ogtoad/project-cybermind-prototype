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
  expected[ref,p]='/'+n if n!='NC' else n
for r,nets in [('J5','GND START RESET_N PWDN_N SCLK_A MOSI_A MISO_A CS1_N CS2_N DRDY1_N DRDY2_N SCLK_B MOSI_B MISO_B CS3_N CS4_N DRDY3_N DRDY4_N GND GND'),('J6','A5V D3V3 GND'),('J7','MCLK GND')]:
 for p,n in enumerate(nets.split(),1):expected[r,str(p)]='/'+n
assert len(expected)==585
assert actual==expected,[(k,expected.get(k),actual.get(k)) for k in set(expected)|set(actual) if expected.get(k)!=actual.get(k)][:10]
print('PASS | 585 pin assignments including 256 converter pins and all 32 input pairs')
print('PASS | shared MCLK and START, dual SPI, four chip selects and four DRDY lines')
print('PASS | 127 physical components' if len(root.findall('components/comp'))==127 else 'Review BOM')
