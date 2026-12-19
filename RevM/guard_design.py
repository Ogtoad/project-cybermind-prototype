"""Generate embedded KiCad symbols, guard pin contracts and BOM."""
import csv,uuid,collections,json
from pathlib import Path
def uid():return str(uuid.uuid4())
def out(file,columns,rows):
 with open(file,'w') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(columns.split());w.writerows(rows)
parts={}
def add(r,v,fp,signals,xy,names=None):
 parts[r]=(v,fp,signals,xy,names or [str(i+1) for i in range(len(signals))])
V='CTRL3';G='GND'
ports=list(csv.DictReader(open('../RevJ2/sockets.csv')))
access='IMU_IRQ FORCE_RDY TRIG_IN DISPLAY_IN MARK_OUT SCL SDA'.split()
signals=[]
for side,(socket,x) in enumerate([('J5',25.4),('J7',40.64)]):
 rows=[r for r in ports if r['Socket']==socket]
 host=[];down=[]
 for r in rows:
  p=r['Module pin'];s=r['Signal']
  if s==G: a=b=G
  elif s=='NC' or s in access:
   a={'0':'ALLOW','31':'ARM','32':'ACTIVE','3V3':V}.get(p);b=None
  else:
   a='H_'+s;b='B_'+s;signals.append(s)
  host.append(a);down.append(b)
 add('J'+str(1+side),'PPTC241LFBN-RC','Connector_PinSocket_2.54mm:PinSocket_1x24_P2.54mm_Vertical',host,(x+5.08,2.8))
 add(socket,'TSW-124-07-G-S','Connector_PinHeader_2.54mm:PinHeader_1x24_P2.54mm_Vertical',down,(x,2.8))
assert len(signals)==22
def rc(r,v,a,b,x,y):
 f='Resistor_SMD:R' if r[0]=='R' else 'Capacitor_SMD:C'
 add(r,v,f+'_0603_1608Metric',[a,b],(x,y))
def cap(i,x,y):rc('C'+str(i),'100n',V,G,x,y)
for i,(x,y) in enumerate([(16,7),(16,18),(16,29),(16,40),(54,42),(54,31)]):
 z=[None]*16;z[0]=z[7]=G;z[14]='DISABLE';z[15]=V
 for a,d,s in zip([2,5,11,14],[4,7,9,12],signals[4*i:4*i+4]):
  z[a-1]='H_'+s;z[d-1]='B_'+s
 add('U'+str(i+1),'TMUX1574PWR','Package_SO:TSSOP-16_4.4x5mm_P0.65mm',z,(x,y),'SEL S1A S1B D1 S2A S2B D2 GND D3 S3B S3A D4 S4B S4A EN_N VDD'.split())
 cap(i+1,x+3,y-4)
for i,(rail,x,y) in enumerate([('A5_MON',54,54),('D3_MON',63,54),(V,16,54)]):
 s='SENSE'+str(i+1)
 add('U'+str(i+7),'TPS3808G01DBVR','Package_TO_SOT_SMD:SOT-23-6',['CLEAR_N',G,'ALLOW' if i==2 else V,None,s,V],(x,y),'RESET_N GND MR_N CT SENSE VDD'.split())
 cap(i+7,x+1,y-3.5)
 rc('R'+str(i*2+1),'110k' if not i else '66k5',rail,s,x+1,y+3.5)
 rc('R'+str(i*2+2),'10k',s,G,x+1,y+5.5)
add('U10','SN74LVC1G74DCTR','Package_SO:SSOP-8_2.95x2.8mm_P0.65mm',['ARM',V,'DISABLE',G,'ACTIVE','CLEAR_N',V,V],(35.5,53),'CLK D Q_N GND Q CLR_N PRE_N VCC'.split())
cap(10,37,49)
for i,(a,b,v,x,y) in enumerate([(V,'CLEAR_N','10k',34,58),('ALLOW',G,'2k2',34,9),('ARM',G,'10k',34,60),(V,'DISABLE','4k7',34,47),('ACTIVE','PERMIT','10k',36,43),('ACTIVE',G,'47k',36,45)]):
 rc('R'+str(i+7),v,a,b,x,y)
add('J3','TSW-104-07-G-S','Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical',['A5_MON',G,'D3_MON',G],(68,51))
add('J4','TSW-102-07-G-S','Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',['PERMIT',G],(6,54))
out('guard/pins.csv','ref pin pin_name net',[(r,j,n,s or 'NC') for r,(_,_,z,_,names) in parts.items() for j,(n,s) in enumerate(zip(names,z),1)])
bom=collections.defaultdict(list)
for r,(v,fp,*_) in parts.items():
 mpn={'100n':'GRM188R71H104KA93D','110k':'RT0603BRD07110KL','66k5':'RT0603BRD0766K5L','10k':'RT0603BRD0710KL','2k2':'RC0603FR-072K2L','4k7':'RC0603FR-074K7L','47k':'RC0603FR-0747KL'}.get(v,v)
 bom[mpn,v,fp].append(r)
out('guard/bom.csv','Candidate_MPN Value Footprint Qty References',[(*key,len(refs),' '.join(refs)) for key,refs in bom.items()])
Path('build/loc.json').write_text(json.dumps({r:val[3] for r,val in parts.items()}))
root=uid();lib=[];objects=[]
def text(t,x,y,size=2):
 objects.append(f'(text "{t}" (at {x} {y} 0)(effects(font(size {size} {size}))(justify left))(uuid "{uid()}"))')
def prop(n,v,x,y,hide=''):
 return f'(property "{n}" "{v}" (at {x} {y} 0)(effects(font(size 1.15 1.15)){hide}))'
text('M1   /   DIGITAL INTERLOCK     •     AFE48    /    ELECTRONIC PHANTOM ONLY',18,16,2.6)
text('J1 + J2   Teensy above       J5 + J7   pins down to receiver       J3   Kelvin sense       J4   logic permit only',18,23)
text('22 switched lines    /    SEL low routes A to D.    GPIO0 qualifies. GPIO31 arms. GPIO32 reads ACTIVE.    CT open.',18,30,1.6)
# Single-sided named pins. Separate blocks on a landscape A2 sheet.
order=['J1','J5','J2','J7']+['U'+str(i) for i in range(1,11)]+['J3','J4']+['R'+str(i) for i in range(1,13)]+['C'+str(i) for i in range(1,11)]
for r,(v,fp,z,loc,names) in parts.items():
 ix=order.index(r)
 if ix<4:x,y=64+ix*126,45
 elif ix<10:x,y=60+(ix-4)*89,130
 else:x,y=53+((ix-10)%7)*79,202+((ix-10)//7)*40
 x=round(round((x-17.08)/1.27)*1.27+17.08,2);y=round(round(y/1.27)*1.27,2)
 name='Block'+r
 sym=f'(symbol "M:{name}"(pin_names(offset 1))(exclude_from_sim no)(in_bom yes)(on_board yes)'+prop('Reference',r[0],0,4)+prop('Value',v,0,2)+f'(symbol "{name}_0_1"(rectangle(start -12 0)(end 12 {-2.54*(len(z)+1)})(stroke(width 0.25)(type default))(fill(type background))))(symbol "{name}_1_1"'
 obj=f'(symbol(lib_id "M:{name}")(at {x} {y} 0)(unit 1)(exclude_from_sim no)(in_bom yes)(on_board yes)(uuid "{uid()}")'+prop('Reference',r,x,y-4)+prop('Value',v,x,y-1.8)+prop('Footprint',fp,x,y,'(hide yes)')
 for j,(label,net) in enumerate(zip(names,z),1):
  h=round(j*2.54,2);yy=round(y+h,2)
  sym+=f'(pin passive line(at -17.08 {-h} 0)(length 5.08)(name "{label}"(effects(font(size 1 1))))(number "{j}"(effects(font(size 1 1)))))'
  obj+=f'(pin "{j}"(uuid "{uid()}"))'
  if net:
   objects.append(f'(wire(pts(xy {x-22.16} {yy})(xy {x-17.08} {yy}))(stroke(width 0)(type default))(uuid "{uid()}"))(label "{net}"(at {x-22.16} {yy} 180)(effects(font(size 1.1 1.1))(justify right bottom))(uuid "{uid()}"))')
  else:objects.append(f'(no_connect(at {x-17.08} {yy})(uuid "{uid()}"))')
 lib.append(sym+'))')
 objects.append(obj+f'(instances(project "Guard-M"(path "/{root}"(reference "{r}")(unit 1)))))')
Path('guard/Guard-M.kicad_sch').write_text(f'(kicad_sch(version 20250114)(generator "cybermind")(uuid "{root}")(paper "A2")(lib_symbols'+''.join(lib)+')\n'+'\n'.join(objects)+'(sheet_instances(path "/"(page "1"))))')
Path('guard/M.kicad_sym').write_text('(kicad_symbol_lib(version 20250114)(generator "cybermind")'+''.join(lib).replace('"M:','"')+')')
Path('guard/sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "M")(type "KiCad")(uri "${KIPRJMOD}/M.kicad_sym")(options "")(descr "")))')
