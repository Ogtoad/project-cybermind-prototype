import os,json
s=open('boardG.py').read()
s=s[:s.index('def at(')]+s[s.index('def txt('):s.index("txt('AXLE")]+"""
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
"""+s[s.index('cache={}'):s.index('for layer,n')]+s[s.index('if len(sys.argv)>1:'):s.index('for i,(x,y) in enumerate([(4,4)')]+"""
if tag=='fixture':
 z=k.ZONE(b);z.SetLayer(k.B_Cu);z.SetNet(nets['/VCM']);z.SetLocalClearance(mm(.25));z.SetMinThickness(mm(.2));z.SetPadConnection(k.ZONE_CONNECTION_FULL);z.AddPolygon(k.VECTOR_VECTOR2I([pt(.55,.55),pt(W-.55,.55),pt(W-.55,H-.55),pt(.55,H-.55)]));b.Add(z)
k.SaveBoard(name+'.kicad_pcb',b)"""
s=s.replace(';loc={}','').replace("os.chdir('RevG')","tag=sys.argv[1];os.chdir('RevH/'+tag);loc=json.load(open('layout.json'))").replace("name='afe32-bench-revG'","name='H-'+tag").replace("W,H=164,132","W,H=loc['size']").replace('SetCopperLayerCount(6)','SetCopperLayerCount(2)').replace('len(sys.argv)>1','len(sys.argv)>2').replace('../routesG','routes').replace('x,y,X,Y,w=map(float,v)','x,y,X,Y=map(float,v);w=.16').replace('k.F_Cu,k.In2_Cu,k.B_Cu','k.F_Cu,k.B_Cu')
open('hboard.py','w').write('import json\n'+s)
for tag,W,H in [('array',84,106),('fixture',78,92)]:
 s=open('orig.cpp').read().replace('164*S,H=132*S',f'{W}*S,H={H}*S').replace('M=L*3','M=L*2').replace('z<3','z<2').replace('add(a.p+2*L,-1,0);','').replace('t=="/GND"||t=="/A5V"','t=="/VCM"').replace('int score=m;', 'int score=m;if(t=="/REF")score+=20000;')
 open('h'+tag+'.cpp','w').write(s)
