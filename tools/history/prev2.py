import csv
print('''<svg xmlns="http://www.w3.org/2000/svg" width="1188" height="1460" viewBox="-8 -21 180 221">
<rect x="-8" y="-21" width="180" height="221" fill="#091622"/>
<g font-family="DejaVu Sans" fill="#e1f3fc"><text y="-13" font-size="4" font-weight="bold">AFE48   /   Rev J2</text><text x="164" y="-13" font-size="2.6" text-anchor="end">164 × 198 mm    •    Six layers    •    Simulator only</text>
<text y="-6" font-size="2.4">Routing overlay    /    Top view</text>''')
for i,(c,t) in enumerate(zip(['#54d6b3','#6995f9','#bd79d9','#ffb74c'],['Front','Inner 2','Back','Clock'])):
 x=81+i*22
 print(f'<circle cx="{x}" cy="-7" r="1.1" fill="{c}"/><text x="{x+3}" y="-6" font-size="2.4">{t}</text>')
print('</g><rect width="164" height="198" stroke="#718493" stroke-width=".2" fill="#102536"/>')
for layer,color in [('2','#bd79d9'),('1','#6995f9'),('0','#54d6b3'),('c','#ffb74c'),('v','#98b0bd')]:
 for l in open('routes2'):
  n,z,x,y,X,Y,w=l.split()
  if z!='v' and (n.startswith('/CLK') or n in ['/XO','/B1','/B2','/B3','/B4','/B5','/B6','/FAN']):z='c'
  if z!=layer:continue
  if z=='v':print(f'<circle cx="{x}" cy="{y}" r=".25" fill="#091622" stroke="{color}" stroke-width=".11"/>')
  else:print(f'<path d="M{x} {y}L{X} {Y}" stroke="{color}" stroke-linecap="round" stroke-width="{.31 if z=="c" else float(w)}"/>')
for line in open('pads2'):
 n,r,p,x,y,a,b,h=line.split()
 x,y,a,b=map(float,(x,y,a,b))
 print(f'<rect x="{x-a}" y="{y-b}" width="{a*2}" height="{b*2}" rx=".08" fill="#ccd6d2"/>')
 if int(h):print(f'<circle cx="{x}" cy="{y}" r=".48" fill="#091622"/>')
for r,v,p,x,y,a,z in list(csv.reader(open('RevJ2/placement.csv')))[1:]:
 if r[0] not in 'UJY':continue
 x,y=float(x),-float(y)
 if r[0]=='J':y=y+25 if r in ['J2','J4','J11'] else y-25 if r in ['J1','J3','J8'] else y+28 if r in ["J5","J7"] else y-6
 if r in ('U5','U6','U7','Y1'):y+=6
 print(f'<rect x="{x-3.6}" y="{y-1.9}" width="7.2" height="3.8" rx=".7" fill="#06131e"/><text x="{x}" y="{y+.83}" text-anchor="middle" fill="#ffffff" font-family="DejaVu Sans" font-weight="bold" font-size="2.3">{r}</text>')
for x,y in [(4,4),(160,4),(4,194),(160,194)]:print(f'<circle cx="{x}" cy="{y}" r="1.35" fill="#091622" stroke="#889dbc" stroke-width=".15"/>')
print('</svg>')
