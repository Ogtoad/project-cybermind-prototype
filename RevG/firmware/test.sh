#!/bin/sh
set -eu
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export PYTHONDONTWRITEBYTECODE=1
for i in 0 1 2;do
 gcc -O2 -Wall -Wextra -Werror -DMODE=$i test.c -o "$tmp/test"
 "$tmp/test" "$tmp/burst"
 python3 - "$tmp/burst" "$i" <<'PY'
from decode import decode,Path,sys
data=bytearray(Path(sys.argv[1]).read_bytes())
r=decode(data)
assert len(r)==2048 and r[0][0]==int(sys.argv[2]) and r[-1][7::8]==[1,2,3,4]
assert r[0][8::8]==[-8388608,-8388608,8388607,8388607]
for k in (0,12,32,40,152):
 bad=data.copy()
 bad[k]^=128
 if k==152:bad[k+1]^=128
 try:decode(bad)
 except ValueError:continue
 raise AssertionError(k)
print('PASS: channel order, signed extremes, tick wrap and malformed data')
PY
 gcc -O2 -Wall -Wextra -Werror -DMODE=$i test_stream.c -o "$tmp/live"
 "$tmp/live" > "$tmp/raw"
 python3 receive.py "$tmp/raw" 2>&1
 python3 - "$tmp/raw" "$i" <<'PY'
import io,sys,pathlib,struct,zlib
from receive import records,row
data=pathlib.Path(sys.argv[1]).read_bytes()
issues=[]
frames=list(records(io.BytesIO(data),issues.append))
assert not issues and len(frames)==10000
assert row(frames[-1])[:2]==[int(sys.argv[2]),9999]
assert row(frames[0])[3::8]==[1,2,3,4]
assert row(frames[0])[4::8]==[-8388608,-8388608,8388607,8388607]
bad=bytearray(data[:1240]);bad[160]^=1
assert len(list(records(io.BytesIO(bad[:-1]),issues.append)))==8 and len(issues)==3
a,b=frames[:2]
for p,n,t in [(a,0xffffffff,0xfffffff0),(b,0,7984)]:
 struct.pack_into('<II',p,4,n,t)
 struct.pack_into('<I',p,120,zlib.crc32(p[:120]))
assert len(list(records(io.BytesIO(a+b),issues.append)))==2 and len(issues)==3
print('PASS stream, ten fault paths, channel order, CRC, gap, truncation, sequence and cycle rollover')
PY
done
python3 test_record.py
for mode in 0 1 2;do
 g++ -std=c++17 -O2 -Wall -Wextra -Werror -I mocks -DARDUINO_TEENSY41 -DMODE=$mode test_usb.cpp -o "$tmp/usb"
 "$tmp/usb" > "$tmp/test.usb"
 python3 receive.py "$tmp/test.usb" 2>&1
 python3 - "$tmp/test.usb" "$mode" <<'PY'
from receive import *
import io
from record_usb import capture,validate
with open(sys.argv[1],"rb") as port:
 dst=io.BytesIO()
 capture(port,dst,100000)
 dst.seek(0)
 validate(dst,100000,int(sys.argv[2]))
data=open(sys.argv[1],'rb').read(124*4)
assert data.startswith(b'F32'+sys.argv[2].encode())
issues=[]
frames=list(records(io.BytesIO(data),issues.append))
assert not issues and len(frames)==4 and row(frames[-1])[3::8]==[1,2,3,4]
assert len(list(records(io.BytesIO(data[:124]+data[248:]),issues.append)))==3 and len(issues)==1
print('PASS USB mode',sys.argv[2], 'short stall recovery, overflow stop, speed check, cycle wrap, sequence loss')
PY
done
