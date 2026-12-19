"""Generate complementary drive tables, synthetic F322 packets and test the inherited decoder."""
import argparse,sys,struct,zlib
from network import *
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'receiver'))
from measure import fit,read
def make(prefix,f,uv,seconds):
    if not 10<=f<=2000 or not 0<uv<=100 or not 1<=seconds<=20:raise ValueError('10–2000 integer Hz, 0–100 uV peak, 1–20 seconds')
    drive=uv*1e-6/gain
    # Shortest cyclic AWG table at 96 kHz with an integer number of cycles.
    t=np.arange(96000//math.gcd(f,96000))/96000
    s=.5*drive*np.sin(2*np.pi*f*t)
    np.savetxt(prefix+'-awg.csv',np.column_stack([t,2.5+s,2.5-s]),delimiter=',',header='seconds,P_volts,N_volts',comments='',fmt='%.12g')
    H=np.array([response(i,f) for i in range(1,9)])
    y=np.imag(np.exp(2j*np.pi*f*np.arange(8000*seconds)[:,None]/8000)*H)*drive
    codes=np.rint(y*8388607*24/4.5).astype(int)
    # Replicate a single modeled fixture for all four independent banks.
    with open(prefix+'-synthetic.bin','wb') as out:
        for i,c in enumerate(codes):
            payload=b'\xc0\0\0'+b''.join(int(v).to_bytes(3,'big',signed=True) for v in c)
            b=struct.pack('<4sII',b'F322',i,(0xfffe0000+75000*i)%2**32)+4*payload
            out.write(b+struct.pack('<I',zlib.crc32(b)))
    with open(prefix+'-synthetic.bin','rb') as src:res=fit(read(src),f,8000,uv)
    err=max(abs(res[:,1]-np.tile(abs(H)*drive*1e6,4)))
    assert err<.025
    print('Synthetic F322 receiver decode, max error in uV peak',err)
    print('Target unloaded uV peak',uv,'J1 differential V peak',drive)
def compare(src,f,uv,rate,bank):
    r=fit(read(src),f,rate,uv)
    w=csv.writer(sys.stdout);w.writerow(['channel','predicted_uV_peak','fitted_uV_peak','error_dB','residual_rms_uV','relative_phase_error_deg'])
    first=(bank-1)*8
    for j in range(8):
        h=response(j+1,f)
        target=uv*abs(h)/gain
        v=r[first+j]
        phase=(v[3]-r[first,3]-np.angle(h/response(1,f),deg=True)+180)%360-180
        w.writerow([first+j+1,*np.round([target,v[1],20*np.log10(max(v[1],1e-12)/target),v[4],phase],6)])
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--hz',type=int,default=500)
    a.add_argument('--uv',type=float,default=10)
    a.add_argument('--prefix',default='example')
    a.add_argument('--seconds',type=int,default=1)
    a.add_argument('--capture',type=argparse.FileType('rb'))
    a.add_argument('--bank',type=int,choices=[1,2,3,4],default=1)
    a.add_argument('--rate',type=float,default=8000)
    args=a.parse_args()
    if args.capture:
        if not 0<args.uv<=100:raise ValueError('positive target up to 100 uV')
        compare(args.capture,args.hz,args.uv,args.rate,args.bank)
    else:make(args.prefix,args.hz,args.uv,args.seconds)
