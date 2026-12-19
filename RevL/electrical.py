"""L1-L3. From RevL with ngspice on PATH. Voltages are small-signal."""
import csv, subprocess, xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from math import hypot

rates={2000:.40,4000:.56,8000:.80}
cases={'low':(100,100),'balanced':(5000,5000),'mismatch':(5000,10000),'high':(10000,10000)}
def check():
    xml=ET.parse('../RevJ2/nets.xml')
    net={(p.get('ref'),int(p.get('pin'))):n.get('name') for n in xml.findall('nets/net') for p in n.findall('node')}
    val={p.get('ref'):p.findtext('value') for p in xml.findall('components/comp')}
    for r in csv.DictReader(open('../RevJ2/channels.csv')):
        i=int(r['channel'])-1
        b=(i//8+1)*100
        cap='C'+str(b+20+i%8)
        assert val[cap].startswith('2n2')
        for side in range(2):
            k=i%8*2+side
            a,s,d='R'+str(b+20+k),'R'+str(b+40+k),'D'+str(b+20+k)
            assert [val[a],val[s],val[d]]==['2k2','1k','BAV199']
            assert net[r['port'],k+1]==net[a,1]
            assert net[a,2]==net[s,1]==net[d,3]
            assert (net[d,1],net[d,2])==('/GND','/A5V')
            assert net[s,2]==net[cap,1+side]==net[r['chip'],16-k]
def spice(name,body,analysis,output):
    path=Path('spice')/(name+'.cir')
    path.write_text(f"""Cybermind bench {name}
{body}
.control
set wr_singlescale
set numdgt=12
{analysis}
wrdata build/{name}.dat {output}
quit
.endc
.end
""")
    out=Path('build')/(name+'.dat')
    out.unlink(missing_ok=True)
    subprocess.run(['ngspice','-n','-b',str(path)],stdout=subprocess.DEVNULL,check=True)
    return np.loadtxt(out).T
def transfer(f,rp,rn,common=False):
    # Each source sees 100 pF loom, 2k2, 4 pF combined clamps, 1k, 10 pF input.
    # Reduce the two loaded ladders to Thevenin sources, then bridge them.
    s=2j*np.pi*f
    def leg(r):
        z=1/(1/r+s*100e-12); v=z/r
        z+=2200; v/=1+s*4e-12*z; z=1/(1/z+s*4e-12)
        z+=1000; v/=1+s*10e-12*z; z=1/(1/z+s*10e-12)
        return v,z
    a,x=leg(rp); b,y=leg(rn)
    return (a-b if common else .5*(a+b))/(1+s*2.2e-9*(x+y))
def sinc(f,rate):
    return (np.sinc(f/rate)/np.sinc(f/1024000))**3
def analog():
    with open('results/analog.csv','w') as stream,open('results/noise.csv','w') as ns:
        w=csv.writer(stream,lineterminator="\n");w.writerow('case Hz diff_gain phase_deg cm_to_diff gain_2k gain_4k gain_8k'.split())
        n=csv.writer(ns,lineterminator="\n");n.writerow('case sps enbw_Hz board_uVrms source_uVrms adc_typ_uVrms rss_uVrms counts_rms'.split())
        for name,(rp,rn) in cases.items():
            body='Cdiff p n 2.2n\n'
            for l,r in zip('pn',(rp,rn)):
                body+=f"""V{l} src{l} 0 dc 0 ac 0.5 {0 if l=='p' else 180}
Re{l} src{l} jack{l} {r}
Cl{l} jack{l} 0 100p
Ra{l} jack{l} k{l} 2200
Cclamp{l} k{l} 0 4p
Rb{l} k{l} {l} 1000
Cin{l} {l} 0 10p
"""
            for cm in [False,True]:
                f,re,im=spice(name+('_cm' if cm else '_diff'),body.replace('ac 0.5 180','ac 1 0').replace('ac 0.5 0','ac 1 0') if cm else body,'ac dec 40 1 1Meg','v(p,n)')
                assert len(f)==241 and np.max(np.abs(re+1j*im-transfer(f,rp,rn,cm)))<1e-8
            for hz in [10,50,100,250,500,1000,2000,4000,10000]:
                t=transfer(hz,rp,rn)
                w.writerow([name,hz,*np.round([abs(t),np.angle(t,deg=True),abs(transfer(hz,rp,rn,True)),
                    *[abs(t*sinc(hz,r)) if hz<r/2 else np.nan for r in rates]],9)])
            # First-order thermal approximation. Lump series sources ahead of differential C.
            for rate,adc in rates.items():
                freq=np.arange(0,512001,2)
                enbw=np.trapezoid(abs(sinc(freq,rate)/(1+2j*np.pi*freq*(6400+rp+rn)*2.2e-9))**2,freq)
                thermal=lambda R:1e6*np.sqrt(4*1.380649e-23*300*R*enbw)
                a,b=thermal(6400),thermal(rp+rn)
                rss=hypot(a,b,adc)
                n.writerow([name,rate,*np.round([enbw,a,b,adc,rss,rss*24*2**23/4.5e6],5)])
def clamps():
    # Exploratory DC sweep only. Ideal sink rails and a generic diode law.
    with open('results/clamps.csv','w') as f:
        w=csv.writer(f,lineterminator="\n");w.writerow('rail_V jack_V pin_V current_into_upper_rail_mA'.split())
        for rail in (0,5):
            src,pin,current=spice('clamp_'+str(rail),f"""Vjack jack 0 0
Vrail rail 0 {rail}
Ra jack k 2200
Rb k pin 1000
Rinput pin 0 1G
Dhigh k rail approx
Dlow 0 k approx
.model approx D(Is=1e-12 N=1.5 Rs=2)""",'dc Vjack -2 7 0.5','v(pin) i(Vrail)')
            assert current[-1]>0 and pin[0]<0 and pin[-1]>rail
            for v,p,i in zip(src,pin,current):w.writerow([rail,v,round(p,6),round(i*1000,6)])

def clocks():
    with open('results/clocks.csv','w') as out:
        w=csv.writer(out,lineterminator="\n");w.writerow('net ohm delay_ns low_V high_V first_rise_ns rising_threshold_crossings'.split())
        for row in csv.DictReader(open('../RevJ2/si_screen.csv')):
            if not row['net'].startswith('/CLK'):continue
            for resistor in (22,33,47):
                delay=row['delay_proxy_ns_6ps_mm']
                t,v=spice(row['net'][1:]+'_'+str(resistor),f"""Vgate in 0 pulse(0 3.3 2n 1n 1n 15n 40n)
Rout in a 17
Rseries a tx {resistor}
Tline tx 0 rx 0 Z0=50 TD={delay}n
Cload rx 0 8p
Rload rx 0 1G""",'tran 5p 35n','v(rx)')
                cross=np.flatnonzero(np.diff((v>1.65).astype(int))==1)
                assert len(cross)
                w.writerow([row['net'],resistor,delay,*np.round([v.min(),v.max(),t[cross[0]+1]*1e9-2],4),len(cross)])
if __name__=='__main__':
    Path('build').mkdir(exist_ok=True)
    check();analog();clamps();clocks()
    print('PASS 96 legs, 8 AC sweeps vs complex solution, 2 clamp screens, 18 clock simulations')
