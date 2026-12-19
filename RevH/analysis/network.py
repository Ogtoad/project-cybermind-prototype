"""Small-signal bench model. Run from RevH. All drive levels are differential peak."""
import csv,cmath,math,itertools,xml.etree.ElementTree as ET
import numpy as np
from pathlib import Path
from collections import defaultdict
def nets(folder):
    root=ET.parse(folder+'/nets.xml')
    parts={i.get('ref'):(i.findtext('value'),i.findtext('footprint')) for i in root.findall('components/comp')}
    pins={(j.get('ref'),int(j.get('pin'))):('NC' if n.get('name').startswith('unconnected-') else n.get('name').lstrip('/')) for n in root.findall('nets/net') for j in n.findall('node')}
    return parts,pins
parts,pins=nets('fixture')
values={'10k':10000,'100':100,'1k':1000,'0':0,'4k99':4990,'9k09':9090,'10n':1e-8,'100n':1e-7}
cases=[(0,0),(1000,1000),(4990,4990),(10000,10000),(4990,10000),(1e-7,1e-7),(1e-8,1e-8),(1e-7,1e-8)]
def ladder(a=10000,b=100,c=10000,d=100):
    return 1/((1+a/b)*(1+c/d)+a/d),1/(1/d+1/(c+1/(1/a+1/b)))
gain,r0=ladder()
def leg(i,k,f):
    v=cases[i-1][k]
    return complex(r0+v) if i<6 else r0+1000+1/(1/9090+2j*math.pi*f*v)
def digital(f):return (np.sinc(f/8000)/np.sinc(f/1024000))**3
def response(i,f):
    return gain* digital(f)/(1+2j*math.pi*f*2.2e-9*(6400+leg(i,0,f)+leg(i,1,f)))
def matrix(i,f):
    # Independent nodal solve of the actual component graph for one channel.
    fixed={'DRV_P':.5,'DRV_N':-.5,'VCM':0}
    z=[]
    for ref,(v,fp) in parts.items():
        if ref[0] in 'RC' and (int(ref[1:])//10+1)//2==i:
            y=1/max(values[v],.0001) if ref[0]=='R' else 2j*math.pi*f*values[v]
            z.append((pins[ref,1],pins[ref,2],y))
    for k,t in enumerate('PN'):z.append((pins['J2',i*2-1+k],t,1/3200))
    z.append(('P','N',2j*math.pi*f*2.2e-9))
    names=sorted({n for a,b,y in z for n in (a,b)}-set(fixed))
    a=np.zeros((len(names),len(names)),complex);b=np.zeros(len(names),complex)
    for l,r,y in z:
        for u,v in [(l,r),(r,l)]:
            if u in fixed:continue
            k=names.index(u);a[k,k]+=y
            if v in fixed:b[k]+=y*fixed[v]
            else:a[k,names.index(v)]-=y
    sol=np.linalg.solve(a,b)
    return (sol[names.index('P')]-sol[names.index('N')])*digital(f)
def check():
    for board,count in [('fixture',60),('array',96)]:
        comp,actual=nets(board)
        target={(r['Ref'],int(r['Pin'])):r['Signal'] for r in csv.DictReader(open(board+'/connections.csv'))}
        assert actual==target and len(target)==len(list(csv.DictReader(open(board+'/connections.csv'))))
        print(board,len(actual),'pin assignments agree')
        assert '0  Errors 0  Warnings 0' in Path(board+'/erc.rpt').read_text()
        text=Path(board+'/drc.rpt').read_text()
        for word in ('DRC violations','unconnected pads','Footprint errors'):assert 'Found 0 '+word in text
        assert sum(l.startswith('X') for l in Path(board+'/CAM-review/H-'+board+'-PTH.drl').read_text().splitlines())==count
        groups=defaultdict(list)
        for ref,(v,fp) in comp.items():
            if ref.startswith('TP'):continue
            if ref[0]=='J':v='2x9' if '2x09' in fp else '1x4'
            groups[v,fp].append(ref)
        with open(board+'/bom.csv','w') as fo:
            w=csv.writer(fo);w.writerow(['Value','Footprint','Qty','Designators','Candidate spec'])
            for (v,fp),refs in sorted(groups.items()):
                spec={'J':'TSW-109-07-G-D' if v=='2x9' else 'TSW-104-07-G-S','R':'0 ohm link' if v=='0' else '0.1% thin film, <=25 ppm/K, characterize matching','C':'5% 25V or higher, measure at operating bias'}[refs[0][0]]
                w.writerow([v,fp,len(refs),' '.join(sorted(refs)),spec])
    _,ar=nets('array')
    pos={r.split()[1]:tuple(map(float,r.split()[3:5])) for r in open('array/pads') if r.split()[1].startswith('TP')}
    for row in csv.DictReader(open('array/geometry.csv')):
        i=int(row['channel']);socket=row['connector']
        assert pos['TP'+str(i)]==(int(row['x_mm']),int(row['y_mm']))
        assert ar['TP'+str(i),1]==ar[socket,int(row['plus'])]==f'S{i:02}'
        assert ar[socket,int(row['minus'])]==ar['TP33',1]=='REF'
        assert ar[socket,17]==ar[socket,18]=='NC'
    print('Array pads and polarity verified for 32 sites')
    with open('analysis/transfer.csv','w') as fo:
        w=csv.writer(fo);w.writerow(['channel','Hz','abs_Zp_ohm','abs_Zn_ohm','phase_Zp_deg','phase_Zn_deg','uV_peak_per_1V_peak_drive','relative_to_unloaded_dB','RC_phase_deg'])
        errors=[]
        for i in range(1,9):
            for f in [1,10,50,60,100,500,1000,1500,2000,3000,4000]:
                p,n=leg(i,0,f),leg(i,1,f);h=response(i,f)
                errors.append(abs(matrix(i,f)/h-1))
                w.writerow([i,f,*[round(x,6) for x in (abs(p),abs(n),np.angle(p,deg=True),np.angle(n,deg=True),1e6*abs(h),20*math.log10(abs(h)/gain),np.angle(h,deg=True))]])
        assert max(errors)<1e-6,max(errors)
        print('88 frequency points on exported graph. Max relative discrepancy',max(errors))
    extremes=[ladder(*[v*(1+s*.001) for v,s in zip([10000,100,10000,100],signs)])[0] for signs in itertools.product([-1,1],repeat=4)]
    print('Nominal uV/V and ohms per leg',gain*1e6,r0,'0.1% divider corners uV/V',min(extremes)*1e6,max(extremes)*1e6)
if __name__=='__main__':check()
