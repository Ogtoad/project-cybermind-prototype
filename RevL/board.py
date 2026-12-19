"""Generate an isolated L3 review board. Run with KiCad CLI 10 available."""
import csv,math,re,shutil,subprocess,uuid
from pathlib import Path
src=Path('../RevJ2/cad')
dst=Path('build/cad')
dst.mkdir(parents=True,exist_ok=True)
for f in src.iterdir():
    if f.is_file():shutil.copyfile(f,dst/f.name)
template=Path("/usr/share/kicad/template/fp-lib-table")
if template.exists():shutil.copyfile(template,dst/"fp-lib-table")
pcb=dst/'AFE48-J2.kicad_pcb'
text=pcb.read_text()
stitches=[(86,96.75),(70.875,27.625),(87.25,27.5),(108.25,164.25),(107,100),(108.125,98.5)]
def ground(s):
    return [tuple(map(float,re.search(r'\(at ([\d.]+) ([\d.]+)\)',v).groups()))
            for v in re.findall(r'\n\t\(via\n(.*?)\n\t\)',s,re.S) if '(net "/GND")' in v]
old=ground(text)
extra=''.join(f'''
    (via (at {x} {y}) (size 0.55) (drill 0.3) (layers "F.Cu" "B.Cu")
      (net "/GND") (uuid "{uuid.uuid5(uuid.NAMESPACE_URL,f'cybermind-L/{x}/{y}')}"))''' for x,y in stitches)
pcb.write_text(text.rstrip()[:-1]+extra+'\n)\n')
subprocess.run(['kicad-cli','pcb','drc','--refill-zones','--save-board','--schematic-parity',
                '--exit-code-violations','-o','build/drc.rpt',str(pcb)],check=True)
new=ground(pcb.read_text())
assert sorted(old+stitches)==sorted(new)
with open('results/returns.csv','w') as f:
    w=csv.writer(f,lineterminator="\n");w.writerow(['net','x_mm','y_mm','old_mm','new_mm','nearest_x','nearest_y'])
    rows=list(csv.DictReader(open('../RevJ2/returns.csv')))
    assert len(rows)==161
    for r in rows:
        p=(float(r['x_mm']),float(r['y_mm']))
        d=lambda q:math.dist(q,p)
        a,b=min(old,key=d),min(new,key=d)
        assert round(d(a),3)==float(r['nearest_ground_via_mm']) and d(b)<=3
        w.writerow([r['net'],*p,round(d(a),9),round(d(b),9),*b])
print('All 161 transitions within 3 mm. Candidate in build/cad only.')
