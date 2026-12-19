"""Map a single-tone phantom capture in array coordinates. Demo uses a mathematical field."""
import argparse,csv,sys
from pathlib import Path
import numpy as np
from matplotlib import pyplot as plt
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'receiver'))
from measure import fit,read
a=argparse.ArgumentParser()
a.add_argument('--capture',type=argparse.FileType('rb'))
a.add_argument('--rate',type=float,default=8000)
a.add_argument('--hz',type=float,default=500)
a.add_argument('--prefix',default='field')
o=a.parse_args()
sites=list(csv.DictReader(open('array/geometry.csv')))
x,y=np.array([[float(r['x_mm']),float(r['y_mm'])] for r in sites]).T
if o.capture:
 result=fit(read(o.capture),o.hz,o.rate,1)
 v=result[:,1]*np.exp(1j*np.deg2rad(result[:,3]))
 title='Measured file   /   '+str(o.hz)+' Hz'
else:
 v=10*np.exp(-((x-37)**2+(y-45)**2)/(2*13**2))*np.exp(-1j*(y-45)*.012)
 title='Synthetic demonstration   /   arbitrary spatial field'
z=v.reshape(4,8).T
delta=np.diff(z,axis=0)
assert np.allclose(delta,np.diff(z+3+2j,axis=0))
with open(o.prefix+'.csv','w') as f:
 w=csv.writer(f);w.writerow(['channel','x_mm','y_mm','peak_uV','phase_deg','next_row_difference_peak_uV'])
 for i,val in enumerate(v):w.writerow([i+1,x[i],y[i],abs(val),np.angle(val,deg=True),abs(v[i+1]-val) if i%8<7 else ''])
fig,axes=plt.subplots(1,2,figsize=(8,6));fig.subplots_adjust(top=.8,left=.09,right=.92,wspace=.3,bottom=.15)
fig.text(.08,.92,'H2    /    '+title,size=14,fontweight='bold',color='#173349')
for a,m,label in zip(axes,[z,delta],['Site minus shared reference','Adjacent-row difference']):
 a.set_title(label,size=10)
 im=a.imshow(abs(m),cmap='viridis',vmin=0,interpolation='nearest')
 a.set_xticks(range(4),['J1','J2','J3','J4'])
 a.set_yticks(range(len(m)),np.arange(len(m))*10+(15 if len(m)==8 else 20));a.set_ylabel('y from top edge (mm)')
 fig.colorbar(im,ax=a,shrink=.8,label='Peak (µV)')
fig.text(.08,.045,'Each square is a sampled site or a pair midpoint. Color scales differ.',size=10)
fig.savefig(o.prefix+'.png',dpi=150)
