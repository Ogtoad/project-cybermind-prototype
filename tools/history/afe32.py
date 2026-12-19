import re,json,uuid,pathlib,copy,csv
p=pathlib.Path('neuro-acquisition-revC')
src=pathlib.Path('neuro-acquisition-revB/afe8-bench-revB.kicad_sch')
project='afe32-bench-revC'
q=lambda s:json.dumps(s,ensure_ascii=False)
uid=lambda:str(uuid.uuid4())
def parse(s):
    tok=re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+',s)
    stack=[]; root=None
    for t in tok:
        if t=='(':
            z=[]
            if stack:stack[-1].append(z)
            stack.append(z)
        elif t==')':
            root=stack.pop()
        else:stack[-1].append(t)
    return root
def dump(n):
    if not isinstance(n,list):return n
    return '('+' '.join(map(dump,n))+')'
def get(n,k):return next((i for i in n if isinstance(i,list) and i and i[0]==k),None)
def prop(n,k):return next((i for i in n if isinstance(i,list) and len(i)>2 and i[0]=='property' and i[1]==q(k)),None)
def un(s):return json.loads(s) if s.startswith('"') else s
def nval(x):return float(x)
def uuids(n):
    if isinstance(n,list):
        if n and n[0]=='uuid':n[1]=q(uid())
        else:
            for x in n:uuids(x)
def write(file,n):file.write_text('('+n[0]+'\n'+'\n'.join(dump(x) for x in n[1:])+'\n)\n')
def make(s):return parse(s)
def mm(k):return f'{k*1.27:.4f}'.rstrip('0').rstrip('.')
def pt(x,y):return f'{mm(x)} {mm(y)}'
def text(x,y,s,size=1.5,bold=False):return make(f'(text {q(s)} (at {pt(x,y)} 0) (effects (font (size {size} {size}) {"(bold yes)" if bold else ""}) (justify left)) (uuid "{uid()}"))')
def wire(a,b):return make(f'(wire (pts (xy {pt(*a)}) (xy {pt(*b)})) (stroke (width 0) (type default)) (uuid "{uid()}"))')
def label(x,y,s):return make(f'(label {q(s)} (at {pt(x,y)} 0) (effects (font (size 1.1 1.1)) (justify left bottom)) (uuid "{uid()}"))')
def hlabel(x,y,name,shape):
    return make(f'(hierarchical_label {q(name)} (shape {shape}) (at {pt(x,y)} 0) (effects (font (size 1.27 1.27)) (justify left)) (uuid "{uid()}"))')
base=parse(src.read_text())
rootuuid=uid(); sheetids=[uid() for _ in range(4)]
ports=[('A5V','passive'),('D3V3','passive'),('GND','passive'),('MCLK','input'),('START','input'),('RESET_N','input'),('PWDN_N','input'),('SCLK','input'),('MOSI','input'),('CS_N','input'),('MISO','tri_state'),('DRDY_N','output')]
ports_dict=dict(ports)
alloc=['ESG 01-08','ESG 09-16','EEG 17-24','EMG 25-30 / ECG 31-32']
sheetnames=['AFE1_ESG_01_08','AFE2_ESG_09_16','AFE3_EEG_17_24','AFE4_EMG_ECG_25_32']
def region(item):
    if item[0] in ('label','text'):
        z=get(item,'at')
        if z:
            x,y=map(nval,z[1:3])
            return 210<x<308 and 40<y<168
    if item[0]=='wire':
        points=get(item,'pts')
        return all(210<nval(x[1])<308 and 40<nval(x[2])<168 for x in points[1:])
    return False

# Child sheets: keep eight-channel electrical design unchanged except replacing
# discrete host/power connectors with hierarchical ports and unique references.
for i in range(1,5):
    child=copy.deepcopy(base);uuids(child)
    get(child,'generator')[1]=q('axle_schematic_generator')
    tb=get(child,'title_block');get(tb,'title')[1]=q(f'AFE{i} / {alloc[i-1]} / bench draft');get(tb,'rev')[1]=q('C0')
    new=[]
    for el in child[1:]:
        if not isinstance(el,list):new.append(el);continue
        k=el[0]
        if k=='symbol':
            rf=prop(el,'Reference');ref=un(rf[2])
            if ref in ('J2','J3') or ref.startswith('#FLG'):continue
            if ref=='U1':newref=f'U{i}'
            elif ref=='J1':newref=f'J{i}'
            elif ref.startswith(('C','R')):newref=ref[0]+str(100*i+int(ref[1:]))
            else:raise ValueError(ref)
            rf[2]=q(newref)
            if ref=='J1':prop(el,'Value')[2]=q('SIMULATOR ONLY '+str(i))
            ins=get(el,'instances');ins[:]=make(f'(instances (project "{project}" (path "/{rootuuid}/{sheetids[i-1]}" (reference "{newref}") (unit 1))))')
        elif k in ('label','text','wire') and region(el):continue
        elif k=='text':
            s=un(el[1])
            if s.startswith('AFE8 /'):el[1]=q(f'AFE{i} / REV C0 — {alloc[i-1]} — ADS1299 BENCH CORE')
            elif s.startswith('DRAFT: C13'):el[1]=q(f'DRAFT: C{i}13 footprint and exact voltage ratings/MPNs must be verified before PCB layout.')
        new.append(el)
    new.append(text(172,34,'PORTS TO 32-CHANNEL TOP SHEET',1.6,True))
    # hlabels connected by local labels in the old host connector area.
    for j,(n,shape) in enumerate(ports):
        y=44+5*j
        new.extend([wire((174,y),(187,y)),label(174,y,n),hlabel(187,y,n,shape)])
    new.extend([text(172,109,'Common clock and START.',1.35),text(172,113,'One SPI pair per 16 channels.',1.35),text(172,117,'Unique CS_N and DRDY_N per ADC.',1.35),text(172,121,'Bias amp, lead-off and SRB disabled.',1.35)])
    write(p/(sheetnames[i-1]+'.kicad_sch'),[child[0],*new])

# Top sheet, genuine hierarchical connections.
root=['kicad_sch',make('(version 20250114)'),make('(generator "axle_schematic_generator")'),make('(generator_version "1.0")'),make(f'(uuid "{rootuuid}")'),make('(paper "A3")'),make('(title_block (title "AFE32 - four synchronized ADC groups") (date "2026-12-17") (rev "C0") (company "Axle AB | bench-only development"))')]
libs={}
def loadlib(id):
    a,b=id.split(':');s=(pathlib.Path('/usr/share/kicad/symbols')/(a+'.kicad_sym')).read_text();start=s.index('\t(symbol '+q(b)+'\n');end=s.index('\n\t)\n',start)+len('\n\t)')
    raw=s[start:end].strip();sym=parse(raw);sym[1]=q(id);libs[id]=sym
    pins={}
    for m in re.finditer(r'\(pin ([^\s]+) [^\s]+\s+\(at ([\d.-]+) ([\d.-]+) ([\d.-]+)\).*?\(name "([^"]*)".*?\(number "([^"]*)"',raw,re.S):
        typ,x,y,a,n,num=m.groups();pins[num]=(float(x)/1.27,-float(y)/1.27,int(float(a)),n,typ)
    return pins
pinmaps={id:loadlib(id) for id in ('Connector_Generic:Conn_02x10_Odd_Even','Connector_Generic:Conn_01x03','Connector_Generic:Conn_01x02','power:PWR_FLAG')}
root.append(['lib_symbols',*libs.values()])
root+= [text(12,13,'AFE32 / REV C0 — SYNCHRONIZED 32-CHANNEL ACQUISITION',2.45,True),
        text(12,19,'ENGINEERING DRAFT • LAB SIMULATOR ONLY • NOT A PATIENT INTERFACE',1.85,True),
        text(12,25,'32 differential channels at 8 kS/s target. Four independent ADS1299 cores, one physical conversion clock.',1.45)]
expected_root=[]
def add_symbol(id,ref,val,x,y,foot,desc):
    pm=pinmaps[id];hide=ref.startswith('#');yy=y+min(dy for dx,dy,a,n,t in pm.values())-3
    attrs=f'(lib_id {q(id)}) (at {pt(x,y)} 0) (unit 1) (exclude_from_sim no) (in_bom {"no" if hide else "yes"}) (on_board {"no" if hide else "yes"}) (dnp no) (uuid "{uid()}")'
    for k,v,fx,fy in [('Reference',ref,x,yy-2),('Value',val,x,yy),('Footprint',foot,x,y),('Datasheet','~',x,y),('Description',desc,x,y)]:
        hidden=hide or k not in ('Reference','Value')
        attrs+=f'(property {q(k)} {q(v)} (at {pt(fx,fy)} 0) (effects (font (size 1.27 1.27))'+(' (hide yes)' if hidden else '')+'))'
    for num in pm:attrs+=f'(pin {q(num)} (uuid "{uid()}"))'
    attrs+=f'(instances (project "{project}" (path "/{rootuuid}" (reference {q(ref)}) (unit 1))))'
    root.append(make('(symbol '+attrs+')'))
    return {num:(round(x+dx,4),round(y+dy,4),a,n,t) for num,(dx,dy,a,n,t) in pm.items()}
def connect(ref,pins,num,net,lead=8):
    x,y,a,n,t=pins[str(num)];dc={0:(-lead,0),180:(lead,0),270:(0,-lead),90:(0,lead)};dx,dy=dc[a]
    x2,y2=x+dx,y+dy;root.extend([wire((x,y),(x2,y2)),label(x2,y2,net)]);expected_root.append([ref,str(num),net])
def conn(id,ref,val,x,y,foot,desc,nets):
    pm=add_symbol(id,ref,val,x,y,foot,desc)
    for i,net in enumerate(nets,1):connect(ref,pm,i,net)
root.extend([text(12,36,'EXTERNAL HOST — STM32 NUCLEO-H743ZI2 (MB1364)',1.55,True)])
host=['GND','START','RESET_N','PWDN_N','SCLK_A','MOSI_A','MISO_A','CS1_N','CS2_N','DRDY1_N','DRDY2_N','SCLK_B','MOSI_B','MISO_B','CS3_N','CS4_N','DRDY3_N','DRDY4_N','GND','GND']
conn('Connector_Generic:Conn_02x10_Odd_Even','J5','3.3V LOGIC',40,55,'Connector_PinHeader_2.54mm:PinHeader_2x10_P2.54mm_Vertical','Host test interface; see host-map.csv',host)
root.extend([text(12,78,'External development controller;',1.35),text(12,82,'SPI1 + SPI3, see host-map.csv.',1.35),text(12,86,'Use wired Ethernet to capture PC.',1.35),text(12,90,'Capture rate: 864 kB/s with status.',1.35)])
root.append(text(12,99,'REGULATED BENCH POWER',1.55,True))
conn('Connector_Generic:Conn_01x03','J6','5V / 3.3V / GND',40,110,'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical','Two regulated lab power rails; common ground',['A5V','D3V3','GND'])
for i,n in enumerate(['A5V','D3V3','GND'],1):
    pm=add_symbol('power:PWR_FLAG',f'#FLG{i:02d}','PWR_FLAG',15+(i-1)*21,125,'','External bench source')
    connect(f'#FLG{i:02d}',pm,1,n,3)
root.append(text(12,137,'CONVERSION CLOCK SOURCE',1.55,True))
conn('Connector_Generic:Conn_01x02','J7','EXTERNAL 2.048MHz',40,147,'Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical','Externally supplied 3.3 V CMOS lab conversion clock',['MCLK','GND'])
root.extend([text(12,158,'One oscillator, identical conversion',1.35),text(12,162,'clock and common START.',1.35),text(12,166,'Validate clock signal integrity.',1.35)])
# Hierarchical sheet coordinates in 1.27-mm grid
for i in range(1,5):
    x=115 if i%2 else 232;y=38 if i<=2 else 125;w=56;h=49
    sid=sheetids[i-1];bus='A' if i<=2 else 'B'
    nets={n:n for n,_ in ports}
    for n in ('SCLK','MOSI','MISO'):nets[n]=n+'_'+bus
    nets['CS_N']=f'CS{i}_N';nets['DRDY_N']=f'DRDY{i}_N'
    a=f'(sheet (at {pt(x,y)}) (size {pt(w,h)}) (stroke (width 0.254) (type default)) (fill (color 0 0 0 0.0000)) (uuid "{sid}")'
    a+=f'(property "Sheetname" {q("ADC "+str(i)+" - "+alloc[i-1])} (at {pt(x,y-2)} 0) (effects (font (size 1.27 1.27)) (justify left bottom)))'
    a+=f'(property "Sheetfile" {q(sheetnames[i-1]+".kicad_sch")} (at {pt(x,y+h+2)} 0) (effects (font (size 1.27 1.27)) (justify left top)))'
    for j,(n,shape) in enumerate(ports):
        if j<10:
            xx=x;yy=y+4+j*4;ang=180;lx=xx-14
        else:
            xx=x+w;yy=y+8+(j-10)*8;ang=0;lx=xx+12
        a+=f'(pin {q(n)} {shape} (at {pt(xx,yy)} {ang}) (effects (font (size 1.27 1.27)) (justify {"left" if ang==180 else "right"})) (uuid "{uid()}"))'
        root.extend([wire((xx,yy),(lx,yy)),label(lx,yy,nets[n])])
    a+=f'(instances (project "{project}" (path "/{rootuuid}/{sid}" (page "{i+1}")))))'
    root.append(make(a))
    root.append(text(x,y+h+7,f'SPI {bus} • 8 channels • 27 bytes/conversion',1.35))
root.extend([text(100,98,'Two independent SPI buses; each serves two converters. No daisy-chain.',1.55,True),
             text(100,103,'Chip selects and data-ready signals remain separate. Capture DRDY edges before SPI clocks.',1.4),
             text(100,108,'8 MHz SCLK target per bus: 432 bits / frame ≈ 54 us shift time within 125 us frame.',1.4),
             text(100,189,'UNVALIDATED BENCH DESIGN — no direct body connection; rail regulation, exact controller pinout, input protection and board layout remain open.',1.35,True),
             text(100,194,'TI ADS1299 SBAS499C §7.6, §10.1.4.1: independent CS, shared serial signals, common clock/START.',1.35)])
root.append(make('(sheet_instances (path "/" (page "1")))'))
write(p/(project+'.kicad_sch'),root)
with (p/'top-pin-intent.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['Ref','Pin','Expected net']);w.writerows(expected_root)
