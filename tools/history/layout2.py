from shapely import Point,box,LineString,STRtree
import math
objects=[]; nets=[];geom=[];rds=[]
def add(n,g,r):
 objects.append(g.buffer(r) if r else g);nets.append(n)
for x in [4,160]:
 for y in [4,194]:add("hole",Point(x,y),2.7)
for l in open("pads2"):
 n,ref,p,x,y,a,b,h=l.split()
 x,y,a,b=map(float,(x,y,a,b));add(n,box(x-a,y-b,x+a,y+b),0)
rows=[l.split() for l in open('kchosen')]
for n,z,*v in rows:
 x,y,X,Y=map(float,v)
 g=Point(x,y) if z=='v' else LineString([(x,y),(X,Y)])
 add(n,g,.275 if z=='v' else .08);geom.append(g)
tree=STRtree(objects)
for (n,z,*v),g in zip(rows,geom):
 w=.16
 if n in ['/D3V3','/Power/VIN7','/Power/RAW7','/Power/FUSED'] and z!='v':
  d=min([g.distance(objects[i]) for i in tree.query(g.buffer(1)) if nets[i]!=n]+[10])
  w=max([.16]+[a for a in [.20,.25,.30,.40,.50] if a/2+.224<=d])
 rds.append(w)
out=open('routes2','w')
for row,w in zip(rows,rds):print(*row,w,file=out)
extra=[]
for (n,z,*v),g in zip(rows,geom):
 if z!='v' or not (n.startswith(('/CLK','/SCLK','/B','/FAN','/START','/RESET','/MISO','/MOSI','/DRDY','/CS','/OE_N')) or n=='/XO'):continue
 def valid(p):
  return all(p.distance(objects[j])>.67 for j in tree.query(p.buffer(.75))) and all(p.distance(o)>.91 for o in extra)
 for r in range(8,31):
  pts=[Point(g.x+r*.125*math.cos(i*math.pi/12),g.y+r*.125*math.sin(i*math.pi/12)) for i in range(24)]
  p=next((p for p in pts if valid(p)),None)
  if p:
   extra.append(p);print('/GND v',p.x,p.y,p.x,p.y,.16,file=out);break
print(len(extra),'stitch vias')
for net in ['/Power/VIN7','/Power/RAW7','/Power/FUSED','/D3V3']:
 print(net,sum(g.length for row,g,w in zip(rows,geom,rds) if row[0]==net and w>.16),sum(g.length for row,g in zip(rows,geom) if row[0]==net))
