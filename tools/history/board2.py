import pcbnew as k, xml.etree.ElementTree as ET,math,sys,os
os.chdir('RevJ2')
name='cad/AFE48-J2'
tree=ET.parse('nets.xml')
b=k.BOARD(); b.SetCopperLayerCount(6)
mm=k.FromMM
def pt(x,y):return k.VECTOR2I(mm(x),mm(y))
W,H=164,198
edge=k.PCB_SHAPE(b);edge.SetShape(k.SHAPE_T_RECT);edge.SetStart(pt(0,0));edge.SetEnd(pt(W,H));edge.SetLayer(k.Edge_Cuts);edge.SetWidth(mm(.05));b.Add(edge)
nets={};nodes={};loc={}
for n in tree.findall('nets/net'):
 s=n.get('name').replace(' / ',' {slash} ');net=k.NETINFO_ITEM(b,s);b.Add(net);nets[s]=net
 for v in n:nodes[v.get('ref'),v.get('pin')]=net
def at(r,x,y,a=0):loc[r]=(x,y,a)
for i in range(1,7):
 right=i%2==0
 y=33+66*((i-1)//2)
 def local(r,x,dy,a=0):at(r,W-x if right else x,y-dy if right else y+dy,a+180*right)
 local('U'+str([0,1,2,3,4,8,9][i]),48,0)
 local('J'+str([0,1,2,3,4,8,11][i]),8,11.43,180)
 for j in range(16):
  dy=(7.5-j)*3.8
  m=100*i+20+j
  local('R'+str(m),15,dy)
  local('D'+str(m),21,dy)
  local('R'+str(m+20),27,dy)
  if not j%2:local('C'+str(i*100+20+j//2),32,dy-1.9,90)
 caps=[(-5,8),(-2.5,8),(0,8),(1,-8),(-3.75,-8),(5.5,-8),(-6.25,-8),(9,-5),(9,-7),(9,-9),(1,12),(2.5,8),(8,14),(6.5,8),(3.25,-8),(3.25,-12), (4.5,8)]
 for j,(dx,dy) in enumerate(caps,1):local('C'+str(100*i+j),48+dx,(dy*1.14 if abs(dy)==8 else dy+1.5 if j==11 else dy),(-90 if dy>0 else 90) if j not in (8,9,10,13,16) else 0)
 for j in range(12):local('R'+str(i*100+j+1),61+4*(j//6),-6+2.4*(j%6))
at('J5',74.38,2.8);at('J7',89.62,2.8);at('J6',80.75,192)
at("U10",83,106);at("C9",86,102);at("R7",81,83);at("R8",74,83);at("Q1",77.5,83);at("F1",78,186);at("D1",83,183,180)
at('Y1',72,94);at('U7',83,94);at('C7',72,90);at('C8',86,89)
for i,(x,y) in enumerate([(77,92),(77,97),(89,97),(89,92),(77,105),(89,108)],1):at('R'+str(i),x,y,180 if i in (1,2,5) else 0)
for i,x in enumerate([70,94]):
 at('U'+str(5+i),x,178)
 for j,(dx,dy) in enumerate([(6,-2),(-6,2),(-7,-2)]):at('C'+str(3*i+j+1),x+dx,178+dy)
at('J9',68,10);at('J10',96,10)
def txt(s,x,y,size=1):
 t=k.PCB_TEXT(b);t.SetText(s);t.SetLayer(k.F_SilkS);t.SetTextSize(pt(size,size));t.SetTextThickness(mm(size*.16));t.SetPosition(pt(x,y));b.Add(t)
txt('AXLE   /   AFE48     REV J2',82,121,1.35);txt('SIMULATOR ONLY',82,125);txt('NO BODY CONTACT',82,128)
txt('J9   EVENTS',68,6,.9);txt('J10   I2C',96,6,.9)
txt('USB    ^',82,5);txt('J6   +7V   /   GND',66,190,.9)
for i in range(1,7):
 x,y,a=loc['J'+str([0,1,2,3,4,8,11][i])];txt('J%d   %02d-%02d'%([0,1,2,3,4,8,11][i],i*8-7,i*8),6 if i%2 else W-6,y+(-33 if i%2 else 33),.85)
out=open('../pads2','w')
cache={}
for c in tree.findall('components/comp'):
 r=c.get('ref');lib,part=c.findtext('footprint').split(':')
 if part not in cache:cache[part]=k.FootprintLoad('/usr/share/kicad/footprints/'+lib+'.pretty',part)
 f=k.Cast_to_FOOTPRINT(cache[part].Duplicate(False))
 f.GetField(k.FIELD_T_DESCRIPTION).SetText(c.findtext('description') or '')
 f.GetField(k.FIELD_T_DATASHEET).SetText(c.findtext('datasheet') or '')
 f.SetFPID(k.LIB_ID(lib,part));f.SetReference(r);f.SetValue(c.findtext('value'));f.Reference().SetVisible(False);f.Value().SetVisible(False)
 f.SetPath(k.KIID_PATH(c.find('sheetpath').get('tstamps')+c.findtext('tstamps')))
 x,y,a=loc[r];f.SetOrientationDegrees(a);f.SetPosition(pt(x,y));b.Add(f)
 for pad in f.Pads():
  n=nodes[r,pad.GetNumber()];pad.SetNet(n)
  box=pad.GetBoundingBox()
  print(n.GetNetname().replace(' ','_'),r,pad.GetNumber(),pad.GetPosition().x/1e6,pad.GetPosition().y/1e6,box.GetWidth()/2e6,box.GetHeight()/2e6,int(pad.GetAttribute()==k.PAD_ATTRIB_PTH),file=out)
out.close()
for layer,n in [(k.In1_Cu,'/GND'),(k.In3_Cu,'/A5V'),(k.In4_Cu,'/GND')]:
 z=k.ZONE(b);z.SetLayer(layer);z.SetNet(nets[n]);z.SetLocalClearance(mm(.22));z.SetMinThickness(mm(.18));z.SetPadConnection(k.ZONE_CONNECTION_FULL);z.AddPolygon(k.VECTOR_VECTOR2I([pt(.55,.55),pt(W-.55,.55),pt(W-.55,H-.55),pt(.55,H-.55)]));b.Add(z)
if len(sys.argv)>1:
 d={s.replace(' ','_'):n for s,n in nets.items()}
 for l in open('../routes2'):
  n,layer,*v=l.split();x,y,X,Y,w=map(float,v)
  if layer=='v':
   t=k.PCB_VIA(b);t.SetPosition(pt(x,y));t.SetDrill(mm(.3));t.SetWidth(mm(.55));t.SetLayerPair(k.F_Cu,k.B_Cu)
  else:
   t=k.PCB_TRACK(b);t.SetLayer([k.F_Cu,k.In2_Cu,k.B_Cu][int(layer)]);t.SetStart(pt(x,y));t.SetEnd(pt(X,Y));t.SetWidth(mm(w))
  t.SetNet(d[n]);b.Add(t)
for i,(x,y) in enumerate([(4,4),(160,4),(4,194),(160,194)],1):
 f=k.FootprintLoad('/usr/share/kicad/footprints/MountingHole.pretty','MountingHole_2.7mm_M2.5')
 f.SetFPID(k.LIB_ID('MountingHole','MountingHole_2.7mm_M2.5'))
 f.SetReference('H'+str(i));f.Reference().SetVisible(False);f.Value().SetVisible(False)
 f.SetAttributes(k.FP_BOARD_ONLY | k.FP_EXCLUDE_FROM_BOM | k.FP_EXCLUDE_FROM_POS_FILES)
 f.SetPosition(pt(x,y));b.Add(f)
k.SaveBoard(name+'.kicad_pcb',b)
