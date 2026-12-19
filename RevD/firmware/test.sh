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
done
