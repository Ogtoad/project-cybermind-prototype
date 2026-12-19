"""L4/L5. Generate synthetic ADC codes or inspect real CMK1 captures."""
from pathlib import Path
import sys, csv, subprocess, argparse, json
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'RevK/host'))
from cybermind import Check,SIZE,require
from electrical import transfer,sinc,rates

uv=4.5e6/24/2**23
tones=np.arange(48)*5+73
def stimulus(rate):
    # One second. Simultaneous distinct tags, then add a common-mode artifact and noise.
    t=np.arange(rate)[:,None]/rate
    phase=np.arange(48)*.061
    h=transfer(tones,5000,10000)*sinc(tones,rate)
    tags=np.real(100*np.exp(1j*(2*np.pi*t*tones+phase))*h)
    h50=transfer(50,5000,10000,True)*sinc(50,rate)
    noise=np.random.default_rng(rate).normal(0,rates[rate],tags.shape)
    data=tags+np.real(10000*h50*np.exp(2j*np.pi*50*t))+noise
    codes=np.rint(data/uv).astype('<i4')
    return codes,h*np.exp(1j*phase),h50

def stream(path,report,seconds=0):
    # Bounded memory even for 30-minute endurance files.
    c=Check();skew=clips=0;counts=[0]*4;last=None;delay=[];block=[]
    with open(path,'rb') as f:
        while buf:=f.read(SIZE):
            r=c.accept(buf)
            if r['kind']:continue
            skew=max(skew,max(r['skew']))
            clips+=sum(v in (-8388608,8388607) for v in r['channels'])
            for j,t in enumerate(r['events']):
                if t is None:continue
                counts[j]+=1
                if j==0:last=t
                if j==1 and last is not None and t>=last:
                    delay.append((t-last)/600000);last=None
            if len(block)<r['rate']:block.append(r['channels'])
    a=c.summary()
    require(a['frames']>=a['rate']*seconds,'short capture')
    require(not clips,'ADC endpoint code')
    a.update(max_irq_spread_us=skew/600,events=counts,seconds=a['frames']/a['rate'],
             paired_display_ms_median=float(np.median(delay)) if delay else None)
    if report:print(json.dumps(a))
    return np.array(block),a

def spectrum(x):
    return np.fft.rfft(x*uv,axis=0)*2/len(x)
def inspect(x,rate,drive,hz,amplitude):
    require(len(x)==rate and 0<hz<rate/2 and amplitude>0,'need one second and valid integer tone')
    z=spectrum(x)[hz];ref=z[drive-1]
    require(abs(ref)>0,'no tone')
    leak=np.abs(z/ref);leak[drive-1]=0
    return dict(gain=abs(ref)/amplitude,phase_deg_vs_block_cosine=np.angle(ref,deg=True),
                worst_other_channel=int(leak.argmax()+1),worst_dBc=20*np.log10(max(leak.max(),1e-15)))

def inject(rate,codes,label):
    p=Path(f'build/{label}-{rate}.cmk')
    with p.open('wb') as out:
        subprocess.run([f'build/inject-{rate}'],input=codes.tobytes(),stdout=out,check=True)
    return p
def run():
    with open('results/recovery.csv','w') as f:
        w=csv.writer(f,lineterminator="\n");w.writerow('sps channel Hz expected_uVpk recovered_uVpk phase_error_deg leakage_dBc residual_uVrms'.split())
        for rate in rates:
            codes,h,h50=stimulus(rate)
            path=inject(rate,codes,'tags')
            x,a=stream(path,False,1)
            assert np.array_equal(x,codes) and a['events']==[1,1,0,0]
            assert abs(a['paired_display_ms_median']-10)<.001
            z=spectrum(x);diag=z[tones,np.arange(48)]
            assert abs(z[50]-10000*h50).max()<.1
            err=diag/(100*h)
            assert abs(err-1).max()<.002
            leak=abs(z[tones]/diag[:,None]);np.fill_diagonal(leak,0)
            assert leak.max()<.002
            z[tones,np.arange(48)]=0;z[50]=0
            rms=np.std(np.fft.irfft(z,axis=0)*rate/2,axis=0)
            assert abs(rms/rates[rate]-1).max()<.1
            for i in range(48):
                w.writerow([rate,i+1,tones[i],*np.round([100*abs(h[i]),abs(diag[i]),np.angle(err[i],deg=True),
                    20*np.log10(leak[i].max()),rms[i]],6)])
            # A separate single-channel injection with known -40 dBc coupling.
            one=np.zeros_like(codes);one[:,0]=np.rint(100*np.cos(2*np.pi*73*np.arange(rate)/rate)/uv)
            one[:,47]=np.rint(one[:,0]*.01)
            y,_=stream(inject(rate,one,'leak'),False)
            d=inspect(y,rate,1,73,100)
            assert d['worst_other_channel']==48 and abs(d['worst_dBc']+40)<.05
            print('PASS',rate,'48 tags, exact codes, timing, 50 Hz, gain/phase/noise and known -40 dBc leak')
            bad=Path('build/bad.cmk')
            data=bytearray(path.read_bytes());data[65]^=1;bad.write_bytes(data)
            try:stream(bad,False)
            except ValueError as e:assert 'CRC' in str(e)
            else:raise AssertionError('corruption accepted')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('capture',nargs='?')
    p.add_argument('--seconds',type=int,default=0)
    p.add_argument('--tone',nargs=3,metavar=('CHANNEL','HZ','UV_PEAK'))
    args=p.parse_args()
    if not args.capture:run()
    else:
        x,a=stream(args.capture,True,args.seconds)
        if args.tone:
            i,h,v=args.tone
            require(a['mode']==2 and 1<=int(i)<=48,'external mode and channel 1..48 required')
            print(json.dumps(inspect(x,a['rate'],int(i),int(h),float(v))))
