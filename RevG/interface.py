"""Balanced differential small-signal model. No electrode contact or protection qualification."""
import csv,math
from math import pi,sin,hypot,sqrt,log10
import numpy as np
from matplotlib import pyplot as plt
def sinc(x):return sin(x)/x if x else 1
def dec(f):return (sinc(pi*f/8000)/sinc(pi*f/1024000))**3
# Series ohms across the pair, differential nF, ideal buffer before network
configs={'Rev F':(4000,10,False),'Rev G':(6400,2.2,False),'G + buffer':(6400,2.2,True)}
def fc(k,rs):
 r,c,buf=configs[k]
 return 1/(2*pi*(r+(0 if buf else 2*rs))*c*1e-9)
def gain(k,rs,f):return dec(f)/hypot(1,f/fc(k,rs))
def db(g):return 20*log10(abs(g))
with open('response.csv','w') as f:
 w=csv.writer(f);w.writerow(['design','source_ohm_per_leg','RC_Hz','frequency_Hz','combined_dB','phase_RC_deg','input_network_white_noise_uVrms_0_1500Hz','including_source_uVrms_0_1500Hz'])
 for k,(r,c,b) in configs.items():
  for rs in [0,50,1000,5000,10000,20000]:
   bw=sum(gain(k,rs,i+.5)**2 for i in range(1500))
   v=4*1.380649e-23*300*r+2*b*(5.5e-9)**2
   for hz in [50,100,500,1000,1500,2096,4000]:
    w.writerow([k,rs,round(fc(k,rs)),hz,*[round(x,4) for x in (db(gain(k,rs,hz)),-math.degrees(math.atan(hz/fc(k,rs))),1e6*sqrt(v*bw),1e6*sqrt((v+4*1.380649e-23*300*2*rs)*bw))]])
# Two nodes before each series chain. Shunt capacitance at source side models cable loading.
with open('imbalance.csv','w') as f:
 w=csv.writer(f);w.writerow(['P_ohm','N_ohm','cable_pF_each','Hz','differential_uV_at_10mV_common_rms'])
 for rp,rn in [(5000,5000),(5000,10000),(1000,10000)]:
  for cp in [50,100,300]:
   for hz in [50,60,500,1500]:
    jw=2j*pi*hz;y=cp*1e-12*jw;zd=1/(jw*2.2e-9);link=1/(6400+zd)
    p,n=np.linalg.solve([[1/rp+y+link,-link],[-link,1/rn+y+link]],[.01/rp,.01/rn])
    uv=abs((p-n)*zd*link)*dec(hz)*1e6
    if rp==rn:assert uv<1e-8
    w.writerow([rp,rn,cp,hz,round(uv,5)])
fig,ax=plt.subplots(1,2,figsize=(11,4.7),sharey=True)
fig.subplots_adjust(top=.74,bottom=.22,wspace=.10,left=.08,right=.96)
fig.text(.08,.90,'AFE32    /    Source impedance and bandwidth',fontsize=17,fontweight='bold',color='#173349')
fig.text(.08,.82,'8 kS/s    •    ADC decimation and differential RC model    •    Dots mark 1.5 kHz',fontsize=10)
for a,rs in zip(ax,[5000,10000]):
 for k,col in zip(configs,['#68728b','#007965','#bb571f']):
  x=np.arange(0,2501,5)
  y=[db(gain(k,rs,f)) for f in x]
  a.plot(x/1000,y,lw=2.4,color=col,label=f'{k}    {y[300]:.2f} dB')
  a.scatter(1.5,y[300],s=28,c=col,zorder=3)
 a.set_title(f'{rs//1000} kΩ per leg',loc='left',size=11,fontweight='bold')
 a.set(xlim=(0,2.5),ylim=(-18,1),xlabel='Frequency (kHz)')
 a.legend(loc='lower left',frameon=False,fontsize=9)
 a.grid(alpha=.22)
 for key in ('top','right'):a.spines[key].set_visible(False)
ax[0].set_ylabel('Gain (dB)')
fig.text(.08,.04,'The buffer curve assumes zero output impedance. The Rev G PCB uses the passive network.',color='#405665',size=9)
fig.savefig('AFE32-RevG-response.png',dpi=180)
