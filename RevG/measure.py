"""Fit a known sinusoid from a Rev G USB simulator file. Requires NumPy."""
import argparse,csv,sys
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'firmware'))
from receive import records,row

def fit(data,freq,rate,amplitude):
    n=len(data)
    if n<rate*5/freq or not 0<freq<rate/2 or amplitude<=0:raise ValueError('Require at least five cycles, passband tone and positive peak amplitude')
    x=2*np.pi*freq*np.arange(n)/rate
    a=np.column_stack([np.ones(n),np.sin(x),np.cos(x)])
    dc,s,c=np.linalg.lstsq(a,data,rcond=None)[0]
    peak=np.hypot(s,c)
    residual=np.sqrt(np.mean((data-a@np.stack([dc,s,c]))**2,axis=0))
    return np.column_stack([dc,peak,20*np.log10(np.maximum(peak,1e-15)/amplitude),np.degrees(np.arctan2(c,s)),residual])
def read(src):
    def bad(msg):raise ValueError(msg)
    chunk=[]
    for i,p in enumerate(records(src,bad)):
        if p[:4]!=b'F322' or int.from_bytes(p[4:8],'little')!=i:bad('Expected complete simulator capture from sequence zero')
        vals=row(p)[3:]
        if any(v in (-8388608,8388607) for v in vals):bad('ADC endpoint reached')
        if i<160000:chunk.append(vals)
    return np.array(chunk,dtype=float)*4500000/(8388607*24)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('capture',type=argparse.FileType('rb'))
    ap.add_argument('hz',type=float)
    ap.add_argument('peak_uv',type=float)
    ap.add_argument('--rate',type=float,default=8000)
    args=ap.parse_args()
    result=fit(read(args.capture),args.hz,args.rate,args.peak_uv)
    out=csv.writer(sys.stdout)
    out.writerow(['channel','DC_uV','peak_uV','gain_dB','phase_deg_relative_to_file_start','residual_rms_uV'])
    for i,x in enumerate(result,1):out.writerow([i,*np.round(x,5)])
