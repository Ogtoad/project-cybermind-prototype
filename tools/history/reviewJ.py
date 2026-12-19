from html import escape
import csv
navy='#10283e';teal='#007569';red='#a83f19'
def rect(x,y,w,h,c):o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{c}"/>')
def txt(x,y,t,z=15,c=navy,b=400):o.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-size="{z}" fill="{c}" font-weight="{b}">{escape(t)}</text>')
def page(n,t):
 global o
 o=['<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 1188 840">']
 rect(0,0,1188,840,'#f7fafb')
 txt(42,43,'AXLE AB    /    AFE48     +     J1      •      ENGINEERING REVIEW                                          18 DEC 2026     /     0'+str(n),16,teal,700)
 txt(42,99,t,36,navy,700)
 txt(42,811,'PHANTOM ONLY    /    NO BODY CONTACT                                      FABRICATION HOLD    •    VERIFY BEFORE RELEASE',15,red,700)
def end(i):open('RevJ1/'+i+'.svg','w').write('\n'.join(o)+'</svg>')
def line(x,y,X,Y):o.append(f'<path d="M{x} {y}L{X} {Y}" stroke="#338779" stroke-width="2.5"/>')
page(1,'Mechanical interfaces')
txt(42,132,'Component side   /   millimetres from upper left   /   +X right, +Y down   /   connector locations are pin 1')
rect(50,165,492,594,navy)
for x in [4,160]:
 for y in [4,194]:o.append(f'<circle cx="{50+x*3}" cy="{165+y*3}" r="5" fill="#ffffff"/>')
for row in csv.DictReader(open('RevJ1/mechanical.csv')):
 r=row['ref'];x=50+float(row['X_mm_right'])*3;y=165+float(row['Y_mm_down'])*3
 if r.startswith('H'):continue
 sign=-1 if float(row['rotation_deg']) else 1
 if 'IDC' in row['package']:
  rect(x+sign*3.81-14,y+sign*30.48-46,28,92,'#347883');txt(x+(23 if sign<0 else -52),y+sign*30+6,r,15,'white',700)
 elif r=='J6':rect(x-9,y-9,26,18,teal);txt(x+24,y+4,r,13,'white')
 else:
  rect(x-4,y-4,8,183 if r in ('J5','J7') else 46,'#527286');txt(x-10 if r in ('J5','J7') else x+(-35 if r=='J9' else 12),y+ (201 if r in ('J5','J7') else 18),r,13,'white')
 o.append(f'<circle cx="{x}" cy="{y}" r="3.5" fill="#ffce72"/>')
for i,u in enumerate([1,2,3,4,8,9]):
 x=50+(116 if i%2 else 48)*3;y=165+99+198*(i//2);rect(x-20,y-20,40,40,'#225272');txt(x-12,y+5,'U'+str(u),15,'white')
txt(198,575,'164 × 198 mm   /   6 layers',15,'white')
for j,(t,ls) in enumerate([('Enclosure datum',['Four Ø2.7 mm holes on a 156 × 190 mm pattern.','M2.5 insulating hardware. Check head and post clearance.','Leave the USB end above J5 and J7 accessible.']),('Input harnesses',['J1 / J2     01–16      •      J3 / J4     17–32','J8     33–40 auxiliary      •      J11     41–48 EEG','Amber dots mark pin 1. Opposite edges rotate 180°.','Use 16 signal wires per keyed 18-position plug.']),('Service and power',['J9 events and J10 sensor bus use 3.3 V logic.','J6 pin 1 is +7 V. Pin 2 is bench ground.','Use mechanical.csv and outline.dxf for dimensions.','Drawing symbols show locations only. Check mating fit.'])]):
 y=201+197*j;txt(590,y,t,23,teal,700)
 for k,l in enumerate(ls):txt(590,y+36+k*27,l,16)
end('mechanical')
page(2,'Power distribution and isolation boundary')
txt(42,133,'Proposed bench installation   /   external USB barrier   /   all receiver connectors share one local ground')
rect(42,167,240,302,'#e1eaf2');rect(309,167,228,302,'#ffe9dc');rect(565,167,581,302,'#d9efec')
for x,a,c in [(59,'HOST',navy),(326,'EXTERNAL',red),(583,'RECEIVER DOMAIN',teal)]:txt(x,202,a,16,c,700)
for x,y,t in [(61,263,'Computer USB'),(325,263,'ISOUSB211 EVM'),(580,263,'Teensy USB'),(859,263,'SPI A + B to six ADCs'),(580,343,'Local 5 V'),(580,411,'J6   +7 V'),(859,390,'U5   5 V analog plane'),(859,433,'U6   3.3 V logic traces')]:txt(x,y,t,17,navy,700)
for a in [(215,257,315,257),(494,257,570,257),(705,257,844,257),(625,320,625,279),(680,405,795,405),(795,385,795,427),(795,385,846,385),(795,427,846,427)]:line(*a)
txt(326,309,'Data barrier only',16,red);txt(326,340,'Local downstream',16);txt(326,366,'power required',16);txt(60,395,'No shared shield',16);txt(60,420,'or ground bypass',16)
for j,(title,lines) in enumerate([('Power checks',['Six converters alone draw an estimated 42.84 mA','on 5 V and 6 mA on 3.3 V. Include U7, Y1, pull-ups,','inrush and switching before selecting a supply.','Check startup, rail droop and clamp backfeed.']),('Boundary checks',['Keep power supplies, sensor wiring, instruments','and cable shields from bridging the barrier.','Verify the complete assembly before energizing.','This board has no onboard isolation.'])]):
 x=45+j*560;txt(x,535,title,23,teal,700)
 for k,t in enumerate(lines):txt(x,578+29*k,t,17)
txt(45,743,'The external isolator and local supplies are outside the PCB BOM. This arrangement has no patient safety qualification.',16,red,700)
end('domains')
