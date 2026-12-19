import csv
from pathlib import Path
import verify
bom=list(csv.DictReader(open('bom.csv')))
parts=[r for row in bom for r in row['References'].split()]
assert len(bom)==19 and all(len(r['References'].split())==int(r['Qty']) for r in bom)
assert len(parts)==len(set(parts))==366 and set(parts)==set(r['Ref'] for r in csv.DictReader(open('placement.csv')))
print('PASS | 19 BOM lines match all 366 placement references')
cam=Path('CAM-review')
plots=[p for p in cam.glob('*.g*') if p.suffix!='.gbrjob']
assert len(plots)==11 and all(p.read_text().strip().endswith('M02*') for p in plots)
assert len([l for l in next(cam.glob('*.drl')).read_text().splitlines() if l.startswith('X')])==696
print('PASS | 11 Gerber end markers, 696 drill coordinates, no CAM geometry inspection')
elf=list(Path('firmware').glob('*.elf'))
assert len(elf)==6 and all(p.read_bytes()[18:20]==b'\x28\0' for p in elf)
print('PASS | 6 ARM ELF images')
