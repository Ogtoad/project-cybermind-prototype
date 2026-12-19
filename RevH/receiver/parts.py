import csv,xml.etree.ElementTree as ET
from collections import defaultdict
groups=defaultdict(list)
for c in ET.parse('nets.xml').findall('components/comp'):
 r=c.get('ref');v=c.findtext('value');fp=c.findtext('footprint')
 assert fp
 if r=='J6':m='B2B-XH-A(LF)(SN)';v='JST XH 7 V input'
 elif r in ('J5','J7'):m='PPTC241LFBN-RC';v='Teensy socket 1x24'
 elif r.startswith('J'):
  n=9 if int(r[1])<5 else 10 if r=='J5' else 2
  m='TSW-1%02d-07-G-'%n+('D' if n>2 else 'S')
  v='2.54 mm header'
 elif r=='U7':m='SN74LVC125APWR'
 elif r=='Y1':m='ASEM1-2.048MHZ-E'
 elif r.startswith('D'):m='BAV199,215'
 elif r.startswith('U'):m=v if v=='ADS1299IPAG' else v+'#PBF'
 else:m={'33':'RC0603FR-0733RL','1k':'RC0603FR-071KL','2k2':'RC0603FR-072K2L','2n2 C0G':'GRM1885C1H222JA01D','12k':'RC0603FR-0712KL','100uF':'T491D107K010AT','22uF':'GRM32ER71E226KE15L','1uF':'GRM21BR71E105KA99L','100nF':'GRM188R71H104KA93D','10nF':'GRM188R71H103KA01D'}[v]
 groups[m,v,fp].append(r)
assert sum(map(len,groups.values()))==367
with open('bom.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['Candidate MPN','Value','Footprint','Qty','References'])
 for k,rs in sorted(groups.items()):w.writerow([*k,len(rs),' '.join(sorted(rs))])
