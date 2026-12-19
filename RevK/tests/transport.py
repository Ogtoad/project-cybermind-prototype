"""Loop back the actual host recorder against short and irregular reads."""
import sys,tempfile,pathlib,types
sys.path.insert(0,'host')
import cybermind as k
class Port:
    def __init__(self,*args,**kwargs):self.buf=b'';self.writes=[];self.n=0
    def __enter__(self):return self
    def __exit__(self,*args):assert self.writes==[b'ARMK',b'X']
    def reset_input_buffer(self):self.buf=b''
    def write(self,b):
        self.writes.append(b[:4])
        if b[:4]==b'ARMK':
            self.buf=raw[:-k.SIZE];assert len(b)==8
        else:self.buf+=raw[-k.SIZE:]
    @property
    def in_waiting(self):return len(self.buf)
    def read(self,n):
        self.n+=1;size=min(n,(self.n*197)%2201+1)
        result,self.buf=self.buf[:size],self.buf[size:];return result
sys.modules['serial']=types.SimpleNamespace(Serial=Port)
k.secrets.randbits=lambda bits:42
with tempfile.TemporaryDirectory() as td:
    src=pathlib.Path(td)/'sim';dst=pathlib.Path(td)/'captured'
    k.synthetic(src,1000,2000);raw=src.read_bytes()
    assert k.record('mock',dst,.5,True)['frames']==1000 and dst.read_bytes()==raw
print('PASS host recorder, fragmented USB, start, stop, byte-exact archive')
