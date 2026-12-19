"""Generate editable cost report from BOM and input rates, Python 3."""
import csv,json,pathlib
from pathlib import Path
bom=list(csv.DictReader(open('bom.csv')))
parts=list(csv.DictReader(open('prices.csv')))
assert {r['Candidate MPN'] for r in bom}=={p['item'] for p in parts[:-2]}
qty={r['Candidate MPN']:int(r['Qty']) for r in bom}
rows=[]
for p in parts:
 r=p['item'];n=qty.get(r,1)
 tiers=[tuple(map(float,t.split('='))) for t in p['tiers'].split()]
 def unit(count):return max(t for t in tiers if t[0]<=count)[1]
 rows.append([r,n,*[unit(i*n) for i in [1,5,10]],p['basis'],p['source']])
def calc(n,i):
 values=[p[1]*p[i+2] for p in rows]
 pcb=[1450,1450,2100][i]
 asm=(25.56+8.21+3.58+16*1.53+n*(1058*.0016+122*.0164+.5+.00003*216.48))*10
 materials=sum(values[:-2])*n
 total=materials+pcb+asm+350+values[-2]*n
 return [n,materials,pcb,asm,350,values[-2]*n,total,total/n,total+values[-1],total/n+values[-1]]
with open('budget.csv','w') as f:
 w=csv.writer(f);w.writerow(['built','pcb_components','bare_pcb_lot','assembly_lot','freight','controllers','lot_before_isolation','each_before_isolation','lot_one_shared_isolator','each_with_own_isolator'])
 for i,n in enumerate([1,5,10]):w.writerow([round(x,2) for x in calc(n,i)])
Path('AFE32-RevG-costs.html').write_text(Path('cost-template.html').read_text().replace('DATA_HERE',json.dumps(rows)))
