import os,sys,pathlib,tempfile,struct,zlib
sys.path.insert(0,'host')
from cybermind import *
with open(sys.argv[1],'rb') as f:
 b=f.read(SIZE)
 d=decode(b)
 assert d['channels']==[*range(1,47),8388607,-8388608]
 assert d['rate']==int(sys.argv[2]) and d['mode']==int(sys.argv[3])
 f.read(SIZE);r=decode(f.read(SIZE));assert r['events'][1]==r['tick']-6
assert replay(sys.argv[1])['frames']==40000
def bad(func,cause):
 try:func()
 except ValueError as e:assert cause in str(e),e
 else:raise AssertionError(cause)
with tempfile.TemporaryDirectory() as td:
 path=pathlib.Path(td)/'s.cmk'
 synthetic(path,1000,8000);assert replay(path)['frames']==1000
 a=bytearray(path.read_bytes())
 a[50]^=1;bad(lambda:decode(a[:SIZE]),'CRC')
 a[50]^=1
 path.write_bytes(a[:-SIZE]);bad(lambda:replay(path),'clean stop')
 path.write_bytes(a[SIZE:]);bad(lambda:replay(path),'sequence')
 path.write_bytes(a[:-1]);bad(lambda:replay(path),'truncated')
 b=bytearray(a[:SIZE]);b[46]=0;struct.pack_into('<I',b,224,zlib.crc32(b[:224]))
 bad(lambda:decode(b),'status')
 print('PASS rate',sys.argv[2],'mode',sys.argv[3],'40000 frames, wrap, channel order, signed limits, event, USB faults and corruption')
