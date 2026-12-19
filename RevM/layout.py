import pcbnew as k, xml.etree.ElementTree as ET,math,sys,os
import json
name='guard/Guard-M'
tree=ET.parse('build/guard.xml')
b=k.BOARD(); b.SetCopperLayerCount(6)
mm=k.FromMM
def pt(x,y):return k.VECTOR2I(mm(x),mm(y))
W,H=72,64
edge=k.PCB_SHAPE(b);edge.SetShape(k.SHAPE_T_RECT);edge.SetStart(pt(0,0));edge.SetEnd(pt(W,H));edge.SetLayer(k.Edge_Cuts);edge.SetWidth(mm(.05));b.Add(edge)
nets={};nodes={};loc={}
for n in tree.findall('nets/net'):
 s=n.get('name').replace(' / ',' {slash} ');net=k.NETINFO_ITEM(b,s);b.Add(net);nets[s]=net
 for v in n:nodes[v.get('ref'),v.get('pin')]=net
loc=json.load(open("build/loc.json"))
def txt(s,x,y,size=1):
 t=k.PCB_TEXT(b);t.SetText(s);t.SetLayer(k.F_SilkS);t.SetTextSize(pt(size,size));t.SetTextThickness(mm(size*.16));t.SetPosition(pt(x,y));b.Add(t)
txt('GUARD M',5.75,4,.9)
txt('USB UP',36,4,.8)
txt('J4',6,51,.9)
txt('J3',68,48,.9)
txt('1',22,2.8,.8)
txt('SENSE',65,45,.8)
out=open('build/pads','w')
cache={}
for c in tree.findall('components/comp'):
 r=c.get('ref');lib,part=c.findtext('footprint').split(':')
 if part not in cache:cache[part]=k.FootprintLoad('/usr/share/kicad/footprints/'+lib+'.pretty',part)
 f=k.Cast_to_FOOTPRINT(cache[part].Duplicate(False))
 f.GetField(k.FIELD_T_DESCRIPTION).SetText(c.findtext('description') or '')
 f.GetField(k.FIELD_T_DATASHEET).SetText(c.findtext('datasheet') or '')
 f.SetFPID(k.LIB_ID(lib,part));f.SetReference(r);f.SetValue(c.findtext('value'));f.Reference().SetVisible(False);f.Value().SetVisible(False)
 f.SetPath(k.KIID_PATH(c.find('sheetpath').get('tstamps')+c.findtext('tstamps')))
 x,y=loc[r];a=0;f.SetOrientationDegrees(a);f.SetPosition(pt(x,y));b.Add(f)
 for pad in f.Pads():
  n=nodes[r,pad.GetNumber()];pad.SetNet(n)
  box=pad.GetBoundingBox()
  print(n.GetNetname().replace(' ','_'),r,pad.GetNumber(),pad.GetPosition().x/1e6,pad.GetPosition().y/1e6,box.GetWidth()/2e6,box.GetHeight()/2e6,int(pad.GetAttribute()==k.PAD_ATTRIB_PTH),file=out)
out.close()
for layer,n in [(k.In1_Cu,'/GND'),(k.In3_Cu,'/CTRL3'),(k.In4_Cu,'/GND')]:
 z=k.ZONE(b);z.SetLayer(layer);z.SetNet(nets[n]);z.SetLocalClearance(mm(.22));z.SetMinThickness(mm(.18));z.SetPadConnection(k.ZONE_CONNECTION_FULL);z.AddPolygon(k.VECTOR_VECTOR2I([pt(.55,.55),pt(W-.55,.55),pt(W-.55,H-.55),pt(.55,H-.55)]));b.Add(z)
if len(sys.argv)>1:
 d={s.replace(' ','_'):n for s,n in nets.items()}
 for l in open('build/routes'):
  n,layer,*v=l.split();x,y,X,Y=map(float,v);w=.16
  if layer=='v':
   t=k.PCB_VIA(b);t.SetPosition(pt(x,y));t.SetDrill(mm(.3));t.SetWidth(mm(.55));t.SetLayerPair(k.F_Cu,k.B_Cu)
  else:
   t=k.PCB_TRACK(b);t.SetLayer([k.F_Cu,k.In2_Cu,k.B_Cu][int(layer)]);t.SetStart(pt(x,y));t.SetEnd(pt(X,Y));t.SetWidth(mm(w))
  t.SetNet(d[n]);b.Add(t)
k.SaveBoard(name+'.kicad_pcb',b)
