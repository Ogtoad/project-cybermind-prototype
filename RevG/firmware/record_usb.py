"""Capture from a freshly reset Teensy CDC port, then check every record."""
import argparse,sys
from receive import records
def capture(port,file,n):
    left=124*n
    while left:
        chunk=port.read(min(left,124*256))
        if not chunk:raise TimeoutError(f'USB stopped with {left} bytes outstanding')
        left-=file.write(chunk)
def validate(file,n,mode):
    def bad(msg):raise ValueError(msg)
    count=0
    for p in records(file,bad):
        if p[:4]!=f'F32{mode}'.encode() or int.from_bytes(p[4:8],'little')!=count%2**32:
            bad('unexpected source, mode or sequence')
        count+=1
    if count!=n:bad('incorrect packet count')
if __name__=='__main__':
    import serial
    ap=argparse.ArgumentParser()
    ap.add_argument('port')
    ap.add_argument('output')
    ap.add_argument('--seconds',type=int,default=60)
    ap.add_argument('--mode',choices=(0,1,2),type=int,default=0)
    args=ap.parse_args()
    if args.seconds<=0:ap.error('duration must be positive')
    n=8000*args.seconds
    with open(args.output,'xb') as out, serial.Serial(args.port,115200,timeout=5) as port:
        port.dtr=True
        capture(port,out,n)
    with open(args.output,'rb') as src:validate(src,n,args.mode)
    print(f'{n} records verified',file=sys.stderr)
