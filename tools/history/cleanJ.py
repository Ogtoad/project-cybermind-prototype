import re
rm={tuple(map(float,p)) for p in re.findall(r'@\(([0-9.]+) mm, ([0-9.]+) mm\): Via',open('RevJ1/drc.rpt').read())}
assert len(rm)==16
f=open('jrfinal','w')
for l in open('jr42'):
 n,z,x,y,*_=l.split()
 if z=='v' and (float(x),float(y)) in rm:rm.remove((float(x),float(y)));continue
 f.write(l)
assert not rm
