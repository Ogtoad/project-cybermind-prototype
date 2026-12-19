"""Insert symmetric nominal stack into review CAD before CAM. No impedance certification."""
from pathlib import Path
import csv
rows=[]
def layer(name,typ,t=0):
 material=' (material "FR4") (epsilon_r 4.15) (loss_tangent 0.02)' if typ in ('core','prepreg') else ''
 rows.append(f'(layer "{name}" (type "{typ}")'+(f' (thickness {t})' if t else '')+material+')')
layer('F.SilkS','Top Silk Screen');layer('F.Paste','Top Solder Paste');layer('F.Mask','Top Solder Mask',.01)
ds=[.1,.18,.83,.18,.1]
assert abs(sum(ds)+.035*6-1.6)<1e-8
for i,l in enumerate(['F','In1','In2','In3','In4','B']):
 layer(l+'.Cu','copper',.035)
 if i<5:layer('dielectric '+str(i+1),'prepreg' if i%2==0 else 'core',ds[i])
layer('B.Mask','Bottom Solder Mask',.01);layer('B.Paste','Bottom Solder Paste');layer('B.SilkS','Bottom Silk Screen')
for p in [Path('guard/Guard-M.kicad_pcb'),Path('receiver/AFE48-M.kicad_pcb')]:
 s=p.read_text()
 if '(stackup' not in s:p.write_text(s.replace('(setup\n','(setup\n(stackup\n'+'\n'.join(rows)+'\n(copper_finish "ENIG")(dielectric_constraints no))\n',1))
