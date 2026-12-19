s=open('afe32.py').read().replace("pathlib.Path('neuro-acquisition-revC')","pathlib.Path('RevD')").replace('revC','revD').replace('C0','D0')
s=s.replace("if ref=='U1':newref",'''if ref=='C13':
                prop(el,'Description')[2]=q('100uF nominal KEMET D, pad 1 positive')
                get(el,'lib_id')[1]=q('Device:C_Polarized')
                prop(el,'Footprint')[2]=q('Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D')
            if ref=='U1':newref''').replace("if ref in ('J2'", """if ref.startswith('R'):prop(el,'Value')[2]=q('12k');prop(el,'Description')[2]=q('12k 1% logic default')
            if ref in ('J2'""")
s=s.replace('DRAFT: C{i}13 footprint and exact voltage ratings/MPNs must be verified before PCB layout.', 'C{i}13: Kemet D, positive pad 1 to VCAP1. Check leakage and startup.').replace("if s.startswith('AFE8 /')", """if s.startswith('External regulated'):el[1]=q('On-board linear regulators. External clock. No patient interface.')
            elif s.startswith('AFE8 /')""")
s=s.replace("    write(p/(sheetnames",'''    import re
    lib=next(z for z in new if z[0]=='lib_symbols')
    raw=pathlib.Path('/usr/share/kicad/symbols/Device.kicad_sym').read_text()
    a=raw.index('\\t(symbol "C_Polarized"\\n')
    sym=parse(raw[a:raw.index('\\n\\t)\\n',a)+3]);sym[1]=q('Device:C_Polarized');lib.append(sym)
    write(p/(sheetnames''')
s=s.replace('Use wired Ethernet to capture PC.', 'SWD capture to PC, burst mode.').replace('rail regulation, exact controller pinout, input protection and board layout remain open.', 'check rail startup, host timing and input protection before layout.')
s=s[:s.index('root.append(text(12,99')]+'''psid=uid()
root.append(make(f'(sheet (at {pt(35,103)}) (size {pt(42,23)}) (stroke (width 0.254) (type default)) (fill (color 0 0 0 0)) (uuid "{psid}") (property "Sheetname" "Power" (at {pt(35,101)} 0) (effects (font (size 1.4 1.4)) (justify left bottom))) (property "Sheetfile" "Power.kicad_sch" (at {pt(35,128)} 0) (effects (font (size 1.27 1.27)) (justify left top))) '+''.join(f'(pin "{n}" passive (at {pt(35,y)} 180) (effects (font (size 1.27 1.27)) (justify left)) (uuid "{uid()}"))' for n,y in zip(['A5V','D3V3','GND'],[108,114,120]))+f'(instances (project "{project}" (path "/{rootuuid}/{psid}" (page "6")))))'))
for n,y in zip(['A5V','D3V3','GND'],[108,114,120]):root.extend([wire((19,y),(35,y)),label(19,y,n)])
root.append(text(12,97,'J6   /   7 V CURRENT-LIMITED LAB INPUT',1.5,True))
'''+s[s.index('root.append(text(12,137'):]
exec(s)
name='Axle:LT1763_fixed'
pins=[('OUT','power_out'),('SENSE','input'),('GND','power_in'),('BYP','passive'),('SHDN_N','input'),('GND','power_in'),('GND','power_in'),('IN','power_in')]
body=''
pm={}
for k,(n,t) in enumerate(pins,1):
    left=k>=5
    x=-14 if left else 14
    y=6-4*((8-k) if left else k-1)
    a=0 if left else 180
    pm[str(k)]=(x,-y,a,n,t)
    body+=f'(pin {t} line (at {pt(x,y)} {a}) (length 5.08) (name "{n}" (effects (font (size 1.27 1.27)))) (number "{k}" (effects (font (size 1.27 1.27)))))'
sym=make(f'(symbol "LT1763_fixed" (pin_names (offset 1.27)) (exclude_from_sim no) (in_bom yes) (on_board yes) (property "Reference" "U" (at 0 14 0) (effects (font (size 1.27 1.27)))) (property "Value" "LT1763_fixed" (at 0 12 0) (effects (font (size 1.27 1.27)))) (symbol "LT1763_fixed_0_1" (rectangle (start -12.7 11.43) (end 12.7 -11.43) (stroke (width 0.254) (type default)) (fill (type background)))) (symbol "LT1763_fixed_1_1" {body}))')
(p/'Axle.kicad_sym').write_text('(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor") '+dump(sym)+')')
(p/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "Axle")(type "KiCad")(uri "${KIPRJMOD}/Axle.kicad_sym")(options "")(descr "")))')
sym[1]=q(name);libs[name]=sym;pinmaps[name]=pm
pinmaps['Device:C']=loadlib('Device:C')
root=['kicad_sch',make('(version 20250114)'),make('(generator "eeschema")'),make(f'(uuid "{uid()}")'),make('(paper "A4")'),make('(title_block (title "AFE32 / linear power") (date "2026-12-17") (rev "D0"))'),['lib_symbols',*libs.values()]]
rootuuid+='/'+psid
root.extend([text(12,14,'AFE32    /    POWER     +7 V DC TO ANALOG AND DIGITAL RAILS',2.4,True),text(12,21,'BENCH ONLY    /    CURRENT-LIMITED SOURCE    /    NO REVERSE-POLARITY PROTECTION    /    NO HUMAN CONTACT',1.4,True)])
conn('Connector_Generic:Conn_01x02','J6','7 V DC',29,38,'Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical','Bench supply',['VIN7','GND'])
for x,n in [(60,'VIN7'),(82,'GND')]:
    connect('flag',add_symbol('power:PWR_FLAG','#FLG'+str(x),'PWR_FLAG',x,34,'',''),1,n,4)
for x,n in [(110,'A5V'),(150,'D3V3'),(190,'GND')]:root.extend([wire((x,36),(x+11,36)),label(x,36,n),hlabel(x+11,36,n,'passive')])
for i,(y,v,n) in enumerate([(65,'5','A5V'),(111,'3.3','D3V3')]):
    b='BYP'+str(5+i)
    root.append(text(12,y-17,('01    ANALOG' if not i else '02    DIGITAL')+'    /    '+v+' V',1.65,True))
    conn(name,'U'+str(5+i),'LT1763CS8-'+v,80,y,'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm','fixed LDO',[n,n,'GND',b,'VIN7','GND','GND','VIN7'])
    for k,d in [("Reference",-14),("Value",-11.5)]:get(prop(root[-17],k),"at")[1:3]=pt(80,y+d).split()
    for j,(x,a,c) in enumerate([(25,'VIN7','GND'),(135,n,b),(175,n,'GND')]):
        r='C'+str(1+i*3+j)
        z=add_symbol('Device:C',r,'10nF' if j==1 else '22uF',x,y,'Capacitor_SMD:'+('C_0603_1608Metric' if j==1 else 'C_1210_3225Metric'),'Local bypass')
        obj=root[-1]
        for k,dy in [('Reference',-1),('Value',1)]:get(prop(obj,k),'at')[1:3]=pt(x+6,y+dy).split()
        connect(r,z,1,a,5);connect(r,z,2,c,5)
    root.append(text(12,y+13,'Tie SENSE to OUT at the regulator. Route BYP capacitor to OUT. Keep both loops short.',1.35))
root.append(text(12,133,'Check effective output capacitance under bias and confirm both rails settle before controller I/O.',1.35))
write(p/'Power.kicad_sch',root)
