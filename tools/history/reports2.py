import base64
exec(open('reviewJ.py').read().split('page(1,')[0].replace('J1','J2').replace('RevJ2/','RevJ2/'))
page(1,'AFE48    /    Six-bank receiver')
txt(42,143,'32 cervical  +  8 auxiliary  +  8 EEG channels     •     164 × 198 mm PCB     •     Six copper layers')
img=base64.b64encode(open('RevJ2/mechanical/exploded.png','rb').read()).decode()
o.append(f'<image x="8" y="185" width="692" height="580" href="data:image/png;base64,{img}" xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="data:image/png;base64,{img}"/>')
for j,(t,a,b) in enumerate([('01    Removable guard','192 × 210 × 34.5 mm assembled','Openings for six looms, USB and J6'),('02    Receiver','552 placements and 1,081 vias','Clock gate and individual drivers'),('03    Insulating tray','4 × M2.5 PCB holes, 4 × M3 lid bolts','OpenSCAD source and two STL files')]):
 y=230+148*j;txt(725,y,t,22,teal,700);txt(725,y+37,a,17);txt(725,y+64,b,17)
txt(720,707,'STL geometry with simplified components.',15);txt(720,733,'Controller and cable assemblies omitted.',15)
end('cover')
s=open('reviewJ.py').read();s=s[s.index('page(1,'):].replace('page(1,','page(2,').replace('page(2,\'Power','page(3,\'Power').replace('RevJ1','RevJ2').replace('30.48','34.29').replace('y+sign*30','y+sign*34').replace('18-position','20-position').replace('Use 16 signal wires per keyed 20-position plug.','20-way ribbon. Isolate cores 17–20 at far end.').replace('Mechanical interfaces','Connector and mounting datums').replace('J6   +7 V','J6 → F1 → D1').replace('(680,405','(724,405').replace('U5   5 V analog plane','U5   5 V analog plane').replace('Power and return paths','Power and return paths')
exec(s)
page(4,'Clock integrity and startup')
txt(42,136,'Clock copper after each 33 Ω resistor   /   summed lengths include pull-down branches')
for j,r in enumerate([r for r in csv.DictReader(open('RevJ2/copper.csv')) if r['net'].startswith('/CLK')]):
 y=193+j*45;txt(42,y,r['net'],16,navy,700);rect(145,y-17,6.4*float(r['sum_mm']),20,teal);txt(755,y,r['sum_mm']+' mm',16);txt(930,y,r['vias']+' vias',16)
def cols(data):
 for j,(t,ls) in enumerate(data):
  x=42+556*j;txt(x,510,t,22,teal,700)
  for i,l in enumerate(ls):txt(x,552+i*28,l,16)
cols([('Fanout',['Y1 drives U10 pin 5. Pin 6 feeds six LVC inputs.','U7 drives banks 1–4. U10 drives banks 5–6.','Allow about 30 pF typical gate load before traces.','Confirm waveforms at the loads and verify no extra','threshold crossings with both SPI buses running.']),('Safe startup for phantom tests',['Hold RUN, START, RESET_N and PWDN_N low.','After stable rails deassert CS, release PWDN_N,','enable RUN and verify clocks. Wait for both tPOR','and VCAP1 readiness before the reset pulse.','Check timing against TI ADS1299 §11.'])])
txt(42,746,'The ground audit flags 7 of 161 digital vias above 3 mm to the nearest ground via. Review returns.csv before ordering.',16,red)
end('clock')
page(5,'Cable assembly    /    6 × 8 differential channels')
txt(42,141,'Lab fixtures only    •    300 mm ribbon blank per assembly    •    schematic pin order, not a mating-face view')
for i,t in enumerate(['Receiver   /   89120-0101','Fixture   /   89116-0101']):txt(60+749*i,197,t,20,teal,700)
for j in range(10):
 y=228+j*34
 for side in range(2 if j<8 else 1):
  x=60+side*756;rect(x,y-18,265,28,'#dbe9ed' if j<8 else '#f7dace')
  txt(x+12,y,str(j*2+1).zfill(2)+'      '+str(j*2+2).zfill(2)+'      '+(['pair '+str(j+1)+'    + / −'] if j<8 else ['GND / GND' if j==8 else 'NC / NC'])[0],15)
 line(330,y-7,805 if j<8 else 529,y-7)
 if j>=8:txt(551,y,'Cut back and insulate separately',15,red,700)
txt(60,600,'Pin 1 stripe at both ends. Retain conductors 1–16 in order. Never join 17 or 18 to the H2 reference.',17,navy,700)
txt(60,645,'J1–J4 → H2 J1–J4, positions 1–16. Verify clearance at the two unused H2 pins before crimping.',16)
txt(60,680,'J8 and J11 → independent phantom breakouts. Label both ends. Check opens, shorts and polarity unpowered.',16)
txt(60,715,'The H2 coupon has a common REF. Test cables separately before checking intentional common connections.',16)
end('cables')
page(6,'Manufacturing estimate    /    SEK excluding VAT')
txt(42,142,'Budgetary estimates   •   18 December 2026   •   USD planning assumption 10 SEK   •   no supplier quotes')
for j,(t,k) in enumerate(zip(['Boards','PCB parts','Bare boards','Assembly','Kits','Freight','Each'],['qty','board_parts','PCB_lot','assembly_lot','kit_lot','logistics','each'])):
 x=52+159*j;txt(x,223,t,17,teal,700)
 for i,r in enumerate(csv.DictReader(open('RevJ2/cost/budget.csv'))):txt(x,277+55*i,f'{float(r[k]):,.0f}',22,navy,700 if j==6 else 400)
txt(52,445,'All columns except “Each” show lot totals. The quantity column counts receivers.',16)
cols([('Included',['Six converters, PCB components and controller,','six harnesses, tray, lid, mounting hardware,','assembly, inspection and freight allowance.','One board uses 5,976 SEK of ADS1299 parts.']),('Outside this budget',['Isolation equipment, local supplies, fixtures,','test instruments, sensor modules, development,','rework and human-use qualification.','Reprice the BOM and obtain assembly quotes.'])])
txt(42,748,'Editable model    /    cost/inputs.csv   +   cost/assumptions.json   →   python3 cost/estimate.py',16,teal,700)
end('budget')
