import csv
from pathlib import Path
import verify
bom=list(csv.DictReader(open('bom.csv')))
parts=[r for row in bom for r in row['References'].split()]
assert len(bom)==18 and all(len(r['References'].split())==int(r['Qty']) for r in bom)
assert len(parts)==len(set(parts))==366 and set(parts)==set(r['Ref'] for r in csv.DictReader(open('placement.csv')))
print('PASS | 18 BOM lines match all 366 placement references')
cam=Path('CAM-review')
plots=[p for p in cam.glob('*.g*') if p.suffix!='.gbrjob']
assert len(plots)==11 and all(p.read_text().strip().endswith('M02*') for p in plots)
assert sorted(sum(l.startswith('X') for l in f.read_text().splitlines()) for f in cam.glob('*.drl'))==[4,716]
print('PASS | 11 Gerber end markers, 716 plated holes and 4 NPTH, no CAM geometry inspection')
elf=list(Path('firmware').glob('*.elf'))
assert len(elf)==6 and all(p.read_bytes()[18:20]==b'\x28\0' for p in elf)
print('PASS | 6 ARM ELF images')
images=list(Path('firmware').glob('usb*.hex'))
assert len(set(i.read_bytes() for i in images))==len(images)==3
for i in images:
 lines=i.read_text().splitlines()
 assert lines[-1]==':00000001FF'
 for l in lines:
  data=bytes.fromhex(l[1:])
  assert l[0]==':' and sum(data)%256==0 and len(data)==5+data[0]
print('PASS | 3 distinct Intel HEX images with valid checksums')
pins=list(csv.DictReader(open('usb-map.csv')))
assert len(pins)==20
for i,p in enumerate(pins,1):
 assert int(p['J5'])==i and '/'+p['Net']==verify.actual['J5',str(i)]
assert len(set(p['Teensy 4.1'] for p in pins))==18
print('PASS | all 20 USB controller harness nets match the schematic')
