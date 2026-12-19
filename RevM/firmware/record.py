"""Loss-intolerant Cybermind K1 stream recorder, validator and replay."""
import argparse,csv,json,pathlib,secrets,struct,time,zlib
HEADER=struct.Struct('<4sBBBBIIQQ6HBB')
SIZE=228
FAULTS='OK ID REG EDGE SKEW INTERVAL DMA LATE STATUS OVERFLOW LINK EVENT GUARD'.split()
def require(value,why):
    if not value: raise ValueError(why)
def decode(buf):
    require(len(buf)==SIZE,'truncated frame')
    require(zlib.crc32(buf[:-4])==int.from_bytes(buf[-4:],'little'),'CRC')
    tag,v,mode,kind,error,rate,epoch,index,tick,*rest=HEADER.unpack_from(buf)
    require(tag==b'CMK1' and v==1 and mode<=2 and kind<=1 and rate in (2000,4000,8000),'header')
    require(kind or error==0,'data flagged')
    skew=rest[:6];mask,levels=rest[6:]
    row=dict(mode=mode,rate=rate,epoch=epoch,index=index,tick=tick,kind=kind,error=error)
    if kind:return row
    require(mask<16 and levels<16 and min(skew)==0 and max(skew)<=1200,'edge metadata')
    values=[];status=[]
    for bank in range(6):
        i=HEADER.size+27*bank
        require(buf[i]>>4==12,'ADC status')
        status.append(buf[i:i+3].hex())
        values.extend(int.from_bytes(buf[j:j+3],'big',signed=True) for j in range(i+3,i+27,3))
    offsets=struct.unpack_from('<4i',buf,208)
    return dict(row,skew=skew,levels=levels,status=status,channels=values,
                events=[tick+d if mask&(1<<i) else None for i,d in enumerate(offsets)])
class Check:
    def __init__(self,epoch=None):
        self.epoch=epoch;self.n=0;self.tick=None;self.config=None;self.end=False
    def accept(self,b):
        r=decode(b);cfg=(r['epoch'],r['mode'],r['rate'])
        require(not self.end and self.n==r['index'],'sequence')
        require(self.epoch is None or self.epoch==cfg[0],'wrong epoch')
        require(self.config in (None,cfg),'configuration changed')
        self.config=cfg
        if r['kind']:
            require(not r['error'],'device fault '+(FAULTS[r['error']] if r['error']<len(FAULTS) else str(r['error'])))
            require(self.n>0 and r['tick']==self.tick,'empty or bad stop')
            self.end=True
        else:
            period=600000000//cfg[2]
            if self.tick is not None:require(abs(r['tick']-self.tick-period)<=period//10,'interval')
            self.tick=r['tick'];self.n+=1
        return r
    def summary(self):
        require(self.end,'missing clean stop')
        return dict(frames=self.n,epoch=self.config[0],mode=self.config[1],rate=self.config[2],clean=True)
def replay(path,out=None,speed=0):
    c=Check()
    with open(path,'rb') as src:
        writer=csv.writer(out) if out else None
        if writer:writer.writerow(['index','tick','levels']+['trigger','display','imu','force']+
                                  ['skew'+str(i+1) for i in range(6)]+['ch'+str(i+1) for i in range(48)])
        while True:
            b=src.read(SIZE)
            if not b:break
            r=c.accept(b)
            if r['kind']:continue
            if speed:
                if not r['index']:t0=time.monotonic();base=r['tick']
                wait=(r['tick']-base)/600000000/speed-(time.monotonic()-t0)
                if wait>0:time.sleep(wait)
            if writer:writer.writerow([r['index'],r['tick'],r['levels'],*r['events'],*r['skew'],*r['channels']])
    return c.summary()
def synthetic(path,n,rate):
    require(n>0,'empty session')
    period=600000000//rate
    with open(path,'xb') as f:
        for i in range(n+1):
            end=i==n
            buf=bytearray(SIZE)
            HEADER.pack_into(buf,0,b'CMK1',1,1,end,0,rate,42,i,min(i+1,n)*period,*([0]*6),0,0)
            if not end:
                for bank in range(6):
                    k=HEADER.size+27*bank;buf[k]=192
                    for j in range(8):
                        amp=bank*8+j+1
                        if (i//(rate//20))%2:amp=-amp
                        buf[k+3+j*3:k+6+j*3]=amp.to_bytes(3,'big',signed=True)
            struct.pack_into('<I',buf,SIZE-4,zlib.crc32(buf[:-4]));f.write(buf)
def record(port,path,seconds,armed):
    require(armed and seconds>0,'confirm stable bench rails with --bench-ready and choose duration')
    import serial
    epoch=secrets.randbits(32);c=Check(epoch)
    with open(path,'xb') as f,serial.Serial(port,115200,timeout=.25,write_timeout=.5) as dev:
        dev.reset_input_buffer();dev.write(b'ARMM'+struct.pack('<I',epoch))
        deadline=time.monotonic()+5;sent=False;buf=bytearray()
        try:
            while not c.end:
                if time.monotonic()>deadline:raise TimeoutError('no valid USB data')
                chunk=dev.read(max(1,min(32768,dev.in_waiting)))
                if not chunk:continue
                f.write(chunk);buf.extend(chunk)
                while len(buf)>=SIZE:
                    b=bytes(buf[:SIZE]);del buf[:SIZE]
                    require(zlib.crc32(b[:-4])==int.from_bytes(b[-4:],'little'),'live CRC')
                    # Keep expensive conversion off the live path.
                    tag,v,m,k,e,hz,session,i,t=HEADER.unpack_from(b)[:9]
                    require(tag==b'CMK1' and v==1 and session==epoch and hz in (2000,4000,8000) and i==c.n,'session or gap')
                    if k:
                        c.accept(b);require(not buf,'trailing data');break
                    c.config=(session,m,hz);c.tick=t;c.n+=1
                    if not sent and c.n>=seconds*hz:dev.write(b'X');sent=True
                deadline=time.monotonic()+2
        finally:
            if not sent:dev.write(b'X')
    return replay(path)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);sub=a.add_subparsers(dest='cmd',required=True)
    s=sub.add_parser('simulate');s.add_argument('path');s.add_argument('--frames',type=int,default=2000)
    s.add_argument('--rate',type=int,choices=[2000,4000,8000],default=2000)
    v=sub.add_parser('replay');v.add_argument('path');v.add_argument('--csv');v.add_argument('--speed',type=float,default=0)
    r=sub.add_parser('record');r.add_argument('port');r.add_argument('path');r.add_argument('--seconds',type=float,default=10)
    r.add_argument('--bench-ready',action='store_true')
    args=a.parse_args()
    if args.cmd=='simulate':synthetic(args.path,args.frames,args.rate);result=replay(args.path)
    elif args.cmd=='record':result=record(args.port,args.path,args.seconds,args.bench_ready)
    elif args.csv:
        with open(args.csv,'x',newline='') as f:result=replay(args.path,f,args.speed)
    else:result=replay(args.path,None,args.speed)
    print(json.dumps(result))
