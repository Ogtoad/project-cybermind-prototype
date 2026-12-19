import json
import pcbnew as k, xml.etree.ElementTree as ET,math,sys,os
tag=sys.argv[1];os.chdir('RevH/'+tag);loc=json.load(open('layout.json'))
name='H-'+tag
tree=ET.parse('nets.xml')
b=k.BOARD(); b.SetCopperLayerCount(2)
mm=k.FromMM
def pt(x,y):return k.VECTOR2I(mm(x),mm(y))
W,H=loc['size']
edge=k.PCB_SHAPE(b);edge.SetShape(k.SHAPE_T_RECT);edge.SetStart(pt(0,0));edge.SetEnd(pt(W,H));edge.SetLayer(k.Edge_Cuts);edge.SetWidth(mm(.05));b.Add(edge)
nets={};nodes={}
for n in tree.findall('nets/net'):
 s=n.get('name').replace(' / ',' {slash} ');net=k.NETINFO_ITEM(b,s);b.Add(net);nets[s]=net
 for v in n:nodes[v.get('ref'),v.get('pin')]=net
def txt(s,x,y,size=1):
 t=k.PCB_TEXT(b);t.SetText(s);t.SetLayer(k.F_SilkS);t.SetTextSize(pt(size,size));t.SetTextThickness(mm(size*.16));t.SetPosition(pt(x,y));b.Add(t)

if tag=='array':
 txt('H2    /    PHANTOM ONLY',42,5,1.3)
 txt('REF',49,97)
 for i in range(32):
  a,by,_=loc['TP'+str(i+1)];txt(str(i+1),a,by+3.65,.85)
 for i in range(4):
  a,by,_=loc['J'+str(i+1)];txt(f'J{i+1}',a+1.27,by-4)
else:
 txt('H1    /    SIMULATOR ONLY',39,4,1.25)
 txt('NO BODY CONTACT',39,86)
 txt('J2',71,32)
 for i,t in enumerate(['P','N','VCM','GND']):txt(t,10,41+2.54*i,.86)
 for i in range(8):txt(str(i+1),64,13.25+9*i)
out=open('pads','w')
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
if len(sys.argv)>2:
 d={s.replace(' ','_'):n for s,n in nets.items()}
 for l in open('routes'):
  n,layer,*v=l.split();x,y,X,Y=map(float,v);w=.16
  if layer=='v':
   t=k.PCB_VIA(b);t.SetPosition(pt(x,y));t.SetDrill(mm(.3));t.SetWidth(mm(.55));t.SetLayerPair(k.F_Cu,k.B_Cu)
  else:
   t=k.PCB_TRACK(b);t.SetLayer([k.F_Cu,k.B_Cu][int(layer)]);t.SetStart(pt(x,y));t.SetEnd(pt(X,Y));t.SetWidth(mm(w))
  t.SetNet(d[n]);b.Add(t)

if tag=='fixture':
 z=k.ZONE(b);z.SetLayer(k.B_Cu);z.SetNet(nets['/VCM']);z.SetLocalClearance(mm(.25));z.SetMinThickness(mm(.2));z.SetPadConnection(k.ZONE_CONNECTION_FULL);z.AddPolygon(k.VECTOR_VECTOR2I([pt(.55,.55),pt(W-.55,.55),pt(W-.55,H-.55),pt(.55,H-.55)]));b.Add(z)
k.SaveBoard(name+'.kicad_pcb',b)