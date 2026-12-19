"""Generate a millimetre A3 overlay from KiCad pad coordinates."""
import csv
from pathlib import Path
lines=['<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297"><rect width="420" height="297" fill="white"/>']
ink='#173345';teal='#087d74';gold='#bd551b';light='#e7f2ef'
def rect(x,y,w,h,fill='none',color=ink):
 lines.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" stroke="{color}" stroke-width=".35" fill="{fill}"/>')
def text(x,y,t,size=3.1,c=ink):
 lines.append(f'<text font-family="DejaVu Sans" x="{x}" y="{y}" font-size="{size}" fill="{c}">{t}</text>')
def dot(x,y,r,c):
 lines.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
def line(a,b,x,y,c=ink):
 lines.append(f'<path d="M{a},{b} L{x},{y}" stroke="{c}" stroke-width=".4"/>')
text(12,14,'CYBERMIND    /    REV M     +     RECEIVER AND DIGITAL GUARD',6)
text(12,22,'M4     ASSEMBLY REVIEW     •     A3     /     1:1 when printed at 100%     /     mm     /     component side     /     north up')
text(332,14,'PHANTOM ONLY',5,gold)
line(12,27,408,27)
text(12,35,'01   Tray, PCB and lid apertures',4)
rect(12,41,192,210,'#f3f5f7');rect(26,47,164,198,'white')
for x in [18,174]:
 for y in [10,200]:dot(12+x,41+y,1.35,ink)
for x in [7,185]:
 for y in [7,203]:dot(x+12,y+41,1.75,ink)
for x in [21,171]:
 for y in [39,105,171]:rect(12+x-11,41+y-24,22,48,'none',gold)
rect(94,228,28,19,'none',gold)
rect(70,44,82,73,'none',gold)
rect(74.98,47,72,64,light,teal)
rect(104.19,48.53,17.78,60.96,'white',teal)
rect(93,41,38,3,'white',gold)
text(107,55,'USB',3,teal)
text(80,76,'GUARD',3.3,teal);text(80,81,'72 × 64')
text(73,132,'AFE48-M   /   164 × 198',4.6)
text(72,140,'Four Ø2.7 holes on 156 × 190 centres')
text(72,146,'PCB origin X14 Y6 relative to tray')
text(72,152,'Guard origin X62.98 Y6 relative to tray')
text(72,158,'USB centre X101.08 relative to tray')
text(72,167,'Orange outlines show service apertures.',3,gold)
text(72,174,'Match cable stripe to the orange pin 1.')
text(72,181,'Omit receiver J9 and J10 under Guard M.')
text(72,188,'C3 and C6 require monitored sense leads.')
text(72,195,'Strain-relieve wires before closing the lid.')
text(95,236,'J6',3)
pads=list(csv.DictReader(open('checks/pads.csv')))
for p in pads:
 r=p['ref'];i=int(p['pin']);x=float(p['x_mm']);y=float(p['y_mm'])
 if p['board']=='receiver':
  if r.startswith('J') and r not in ['J9','J10']:
   dot(x+26,y+47,.72 if i==1 else .43,gold if i==1 else ink)
   if i==1 and r not in ['J5','J7','J6']:text(x+20,y+47+(6 if x<80 else -4),r)
  if r in ['C3','C6'] and i==1:
   dot(x+26,y+47,1.15,teal);text(x+22,y+44,r+'.1')
 else:
  if r.startswith('J'):
   dot(x+226,y+51,.77 if i==1 else .43,gold if i==1 else ink)
   if i==1:text(x+223,y+49,r,2.4)
  else:dot(x+226,y+51,.25,teal)
text(222,35,'02   Guard orientation and sense lead map',4)
rect(226,51,72,64,'none',teal)
for j,t in enumerate(['J1 / J2    top sockets for Teensy','J5 / J7    underside posts into receiver','Pin 1 north for all four rows.','J3.1    A5V at C3.1   (61.525, 176)','J3.2    GND at C3.2','J3.3    D3V3 at C6.1   (85.525, 176)','J3.4    GND at C6.2','J4.1    PERMIT through 10 kΩ','J4.2    GND   /   no load drive']):
 text(306,54+7*j,t,3.35)
text(222,130,'03   Section through sockets    /    1:1 nominal envelopes',4)
rect(226,180,164,1.6,teal)
rect(274.98,167.4,72,1.6,teal)
for x in (300.38,315.62):rect(x-1.27,169,2.54,11,ink)
for x in (305.46,320.7):rect(x-1.27,156.4,2.54,11,ink)
rect(304.19,154.8,17.78,1.6,teal)
rect(212,189.6,192,3,ink)
rect(212,158.1,46,2.5,gold);rect(352,158.1,52,2.5,gold)
text(225,151,'Z32 lid underside');text(326,151,'Z36.2 module underside')
text(352,170,'Z23.6 guard underside')
text(226,177,'Z11 receiver underside')
text(222,202,'Assumed 11 mm gaps. Measure both mated stacks and check underside solder clearance.')
text(222,217,'04   Assembly order',4)
for i,t in enumerate(['Fit the two downward headers in an unpowered alignment jig. Inspect all 48 positions.',
 'Check sense polarity and continuity. Fit the Guard before the controller, USB north.',
 'Leave the phantom disconnected until the external inhibit chain has passed testing.',
 'Check cable overmold, lid, wire bend radius and screw clearances on the first print.']):
 text(222,227+i*7,t,3.2)
line(12,260,408,260)
line(12,273,112,273);line(12,271,12,275);line(112,271,112,275)
text(12,282,'100 mm print check    /    no page scaling')
text(222,275,'NOT RELEASED FOR FABRICATION',4.5,gold)
text(222,282,'Open bench fixture    •    no patient isolation    •    verify physical mating')
Path('mechanical/assembly.svg').write_text('\n'.join(lines)+'</svg>\n')
