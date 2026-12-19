exec(open('make.py').read().replace('RevD','RevE').replace('revD','revE').replace('D0','E0'))
import glob
project='afe32-bench-revE'
def block(key,names):
    pm={};body=''
    for k,data in enumerate(names,1):
        n,t=data.split()
        left=k<=(len(names)+1)//2
        x=-10 if left else 10
        y=((len(names)+1)//2-1)*2-4*((k-1) if left else len(names)-k)
        a=0 if left else 180
        pm[str(k)]=(x,-y,a,n,t)
        body+=f'(pin {t} line (at {pt(x,y)} {a}) (length 3.81) (name "{n}" (effects (font (size 1 1)))) (number "{k}" (effects (font (size 1 1)))))'
    h=mm(((len(names)+1)//2-1)*2+2)
    obj=make(f'(symbol "{key}" (pin_names (offset 0.6)) (exclude_from_sim no) (in_bom yes) (on_board yes) (property "Reference" "U" (at 0 24 0) (effects (font (size 1.27 1.27)))) (property "Value" "{key}" (at 0 21 0) (effects (font (size 1.27 1.27)))) (symbol "{key}_0_1" (rectangle (start -8.89 {h}) (end 8.89 -{h}) (stroke (width 0.25) (type default)) (fill (type background)))) (symbol "{key}_1_1" {body}))')
    ax.append(copy.deepcopy(obj));obj[1]=q('Axle:'+key);libs['Axle:'+key]=obj;pinmaps['Axle:'+key]=pm
ax=parse((p/'Axle.kicad_sym').read_text())
block('BAV199',['A1 passive','K2 passive','TAP passive'])
block('XO',['OE input','GND power_in','OUT output','VDD power_in'])
block('LVC125',[(a+' '+('power_in' if a in ('GND','VCC') else 'output' if 'Y' in a else 'input')) for a in 'OE1n A1 Y1 OE2n A2 Y2 GND Y3 A3 OE3n Y4 A4 OE4n VCC'.split()])
write(p/'Axle.kicad_sym',ax)
pinmaps['Device:R']=loadlib('Device:R')
top=parse((p/(project+'.kicad_sch')).read_text());tid=un(get(top,'uuid')[1])
def use(k):
    lib=get(root,'lib_symbols')
    if not any(z[1]==q(k) for z in lib[1:]):lib.append(libs[k])
def part(ref,v,x,y,nets):
    k='Device:'+ref[0];use(k)
    pm=add_symbol(k,ref,v,x,y,('Capacitor_SMD:C' if k[-1]=='C' else 'Resistor_SMD:R')+'_0603_1608Metric','RC')
    for f,dy in [('Reference',-1),('Value',1)]:get(prop(root[-1],f),'at')[1:3]=pt(x+6,y+dy).split()
    for j,n in enumerate(nets,1):connect(ref,pm,j,n,3)
for i,sheet in enumerate(sheetnames,1):
    f=p/(sheet+'.kicad_sch');root=parse(f.read_text());get(root,'paper')[1]=q('A2')
    rootuuid=tid+'/'+sheetids[i-1]
    use('Axle:BAV199')
    for item in root[1:]:
        if item[0]=='label' and un(item[1]).startswith('CH') and float(get(item,'at')[1])<80:item[1]=q('IN'+un(item[1])[2:])
        if item[0]=='text':item[1]=item[1].replace('External clock','Buffered clock')
    root.append(text(12,207,'SIMULATOR INPUTS    /    Current limiting, rail clamps and differential RF filtering',1.8,True))
    for j in range(8):
        x=14+(j%4)*110;y=216+43*(j//4)
        root.append(text(x,y-5,'CH %02d    /    LOCAL %d'%((i-1)*8+j+1,j+1),1.5,True))
        for b,suffix in enumerate('PN'):
            a=i*100+20+2*j+b; yy=y+8+17*b;net=str(j+1)+'_'+suffix
            part('R'+str(a),'2k2',x,yy,['IN'+net,'K'+net])
            conn('Axle:BAV199','D'+str(a),'BAV199',x+38,yy,'Package_TO_SOT_SMD:SOT-23','Rail clamp',['GND','A5V','K'+net])
            part('R'+str(a+20),'1k',x+64,yy,['K'+net,'CH'+net])
        part('C'+str(i*100+20+j),'4n7',x+88,y+18,[f'CH{j+1}_P',f'CH{j+1}_N'])
    root.append(text(12,298,'BAV199 terminal 3 is the diode junction. Clamp current can raise A5V. No surge or patient rating.',1.4))
    write(f,root)
root=top;rootuuid=tid
for z in list(root[1:]):
    if z[0]=='symbol' and prop(z,'Reference')[2]=='"J7"':root.remove(z)
    if z[0]=='wire' and float(get(z,'pts')[1][1])<80 and 176<float(get(z,'pts')[1][2])<195:root.remove(z)
    if z[0]=='label':
        x,y=map(float,get(z,'at')[1:3])
        if x<80 and 176<y<195:root.remove(z)
        elif z[1]=='"MCLK"':z[1]=q('CLK'+str(1+int(x>200)+2*int(y>140)))
    if z[0]=='text':
        if 137<=round(float(get(z,'at')[2])/1.27)<=166 and float(get(z,'at')[1])<80:root.remove(z)
        else:z[1]=z[1].replace('SWD capture to PC, burst mode.','UART4 DMA stream via host PA0.').replace('Capture rate: 864 kB/s with status.','Raw converter traffic: 864 kB/s.')
for k in ['Axle:XO','Axle:LVC125']:use(k)
for z in list(root[1:]):
    if z[0]=='text' and 185<float(get(z,'at')[2])/1.27: get(z,'at')[1]=mm(112)
root.append(text(12,136,'2.048 MHz    /    Buffered conversion clock',1.5,True))
conn('Axle:XO','Y1','ASEM1 2.048 MHz',29,151,'Oscillator:Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm','3V3 CMOS',['D3V3','GND','XO','D3V3'])
conn('Axle:LVC125','U7','SN74LVC125A',72,155,'Package_SO:TSSOP-14_4.4x5mm_P0.65mm','Buffer','GND XO B1 GND XO B2 GND B3 XO GND B4 XO GND D3V3'.split())
for i in range(4):part('R'+str(i+1),'33',15+21*i,184,['B'+str(i+1),'CLK'+str(i+1)])
for i in range(2):part('C'+str(7+i),'100nF',15+20*i,166,['D3V3','GND'])
write(p/(project+'.kicad_sch'),root)
