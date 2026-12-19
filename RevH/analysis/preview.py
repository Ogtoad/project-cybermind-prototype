from network import *
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle
fig,axes=plt.subplots(1,2,figsize=(11,7))
fig.patch.set_facecolor('#101e2b')
fig.subplots_adjust(left=.045,right=.955,bottom=.115,top=.81,wspace=.10)
fig.text(.05,.926,'AFE32    /    Rev H     •     Bench fixtures',color='white',fontsize=20,fontweight='bold')
fig.text(.05,.87,'Top view   /   green front copper   •   blue rear traces   •   gold exposed sites    /    VCM fill hidden',color='#bcd4dd',size=11)
for ax,tag,title in zip(axes,['fixture','array'],['H1   /   Attenuator and RC bank','H2   /   32-site field phantom']):
 w,h=(78,92) if tag=='fixture' else (84,106)
 ax.set(xlim=(-1,w+1),ylim=(h+1,-1),aspect='equal');ax.axis('off')
 ax.add_patch(Rectangle((0,0),w,h,facecolor='#132f40',edgecolor='#7998b1'))
 ax.set_title(title,color='white',loc='left',size=13,pad=8)
 for l in open(tag+'/routes'):
  n,z,*v=l.split();x,y,X,Y=map(float,v)
  if z=='v':ax.add_patch(Circle((x,y),.25,ec='white',fc='#101e2b',lw=.35))
  else:ax.plot([x,X],[y,Y],color=['#69dbb0','#77aaff'][int(z)],lw=.58,zorder=1.5)
 for l in open(tag+'/pads'):
  net,ref,p,x,y,a,b,hole=l.split();x,y,a,b=map(float,(x,y,a,b))
  if ref.startswith('TP'):
   ax.add_patch(Circle((x,y),2,fc='#ffc76a',ec='none',zorder=3))
   ax.text(x,y,ref[2:] if ref!='TP33' else 'R',va='center',ha='center',size=7,fontweight='bold',color='#102736',zorder=4)
  else:
   ax.add_patch(Rectangle((x-a,y-b),a*2,b*2,facecolor='#e4ecee',zorder=2))
   if hole=='1':ax.add_patch(Circle((x,y),.46,fc='#111c29',zorder=3))
   if ref.startswith('J') and p=='1':ax.text(x+1.25,y-3,ref,color='white',size=9,ha='center')
 if tag=='fixture':
  for j in range(8):ax.text(64,14+9*j,str(j+1),size=9,color='white',ha='center',bbox=dict(facecolor='#102736',edgecolor='none',pad=.8))
  ax.text(39,5,'78 × 92 mm     /     8 differential pairs',color='white',size=10,ha='center')
 else:
  ax.text(42,6,'84 × 106 mm     /     10 mm pitch',size=10,color='white',ha='center')
  ax.text(47,98,'Shared reference',color='white',size=8)
fig.text(.05,.05,'Rigid laboratory prototypes only. No human connection. Use KiCad for exact geometry.',size=11,color='#bcd4dd')
fig.savefig('AFE32-RevH-layout.png',dpi=180)
plt.close()
fig,ax=plt.subplots(1,2,figsize=(11,5.3));fig.subplots_adjust(top=.74,bottom=.23,wspace=.26,left=.08,right=.96)
fig.text(.08,.90,'H1    /    Predicted impedance and received signal',fontsize=17,fontweight='bold',color='#173349')
fig.text(.08,.82,'10 µV peak unloaded   •   ADS1299 at 8 kS/s   •   Differential RC and digital response included',fontsize=10)
for i,col,label in [(1,'#667889','1   Baseline'),(4,'#af5a35','4   10 kΩ'),(6,'#005f71','6   100 nF'),(7,'#6f50a5','7   10 nF')]:
 x=np.geomspace(1,3000,400)
 ax[0].semilogx(x,[abs(leg(i,0,f))/1000 for f in x],label=label,color=col,lw=2)
 ax[1].plot(np.arange(1,3000),[abs(response(i,f))*10/gain for f in range(1,3000)],label=label,color=col,lw=2)
for a,title,y in zip(ax,['Source impedance per leg','Predicted ADC input-equivalent peak'],['Magnitude (kΩ)','Peak (µV)']):
 a.set_title(title,loc='left',size=11,fontweight='bold');a.set(xlabel='Frequency (Hz)',ylabel=y,ylim=(0,11))
 a.grid(alpha=.22);a.spines[['top','right']].set_visible(False)
fig.legend(*ax[0].get_legend_handles_labels(),loc='lower center',ncol=4,frameon=False,bbox_to_anchor=(.5,.025))
fig.savefig('AFE32-RevH-response.png',dpi=180)
