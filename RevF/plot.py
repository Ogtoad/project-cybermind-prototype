from matplotlib import pyplot as plt
import numpy as np
x=np.linspace(0,4000,801)
fig,axes=plt.subplots(1,2,figsize=(11,4.7),sharey=True)
fig.subplots_adjust(left=.085,right=.97,top=.75,bottom=.22,wspace=.1)
fig.text(.085,.9,'AFE32    /    Input response at 8 kS/s',fontsize=17,fontweight='bold',color='#173349')
fig.text(.085,.83,'Calculated differential RC and ADC decimation response, with matched source resistance on both legs',fontsize=10)
for ax,rs in zip(axes,[0,5000]):
 for name,r,c,col in [('Rev E',6400,4.7e-9,'#5160b4'),('Rev F',4000,10e-9,'#007965')]:
    h=20*np.log10((np.sinc(x/8000)/np.sinc(x/1024000))**3/np.hypot(1,2*np.pi*x*(r+2*rs)*c))
    ax.plot(x/1000,h,label=name+'   %.2f dB at 1.5 kHz'%h[300],color=col,lw=2.3)
    ax.scatter(1.5,h[300],s=28,c=col,zorder=3)
 ax.set_title(('Ideal voltage source' if not rs else '5 kΩ per leg'),loc='left',size=11,fontweight='bold')
 ax.axvline(1.5,c='#96a1a5',ls=':',lw=1)
 ax.set(xlim=(0,4),ylim=(-25,1),xlabel='Frequency (kHz)')
 ax.legend(loc='lower left',frameon=False,fontsize=9)
 ax.grid(alpha=.22)
 for k in ('top','right'):ax.spines[k].set_visible(False)
axes[0].set_ylabel('Gain (dB)')
fig.text(.085,.04,'Model only   •   No allowance for tolerances, leakage, cable capacitance or aliasing',color='#405665',size=9)
fig.savefig('AFE32-RevF-response.png',dpi=180)
