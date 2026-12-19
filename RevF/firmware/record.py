"""Record complete raw UART bytes to a new file, then run receive.py."""
import argparse,time,sys

def record(port,out,duration):
    start=time.monotonic()
    size=0
    while time.monotonic()-start<duration:
        chunk=port.read(32768)
        if not chunk:
            raise TimeoutError('No UART data for two seconds')
        size+=out.write(chunk)
    print(f'{size} bytes in {time.monotonic()-start:.3f} s',file=sys.stderr)

if __name__=='__main__':
    import serial
    ap=argparse.ArgumentParser()
    ap.add_argument('port')
    ap.add_argument('output')
    ap.add_argument('--seconds',type=float,default=60)
    args=ap.parse_args()
    if args.seconds<=0:ap.error('duration must be positive')
    with serial.Serial(args.port,12000000,timeout=2) as port,open(args.output,'xb') as out:
        record(port,out,args.seconds)
