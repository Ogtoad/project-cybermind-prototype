s=open('afe32.py').read().splitlines()
exec('\n'.join(s[:37]+s[92:102]+s[105:119]).replace("root.append(['lib_symbols',*libs.values()])",""))
p=pathlib.Path('RevG');project='afe32-bench-revG'
for f in pathlib.Path('RevF').glob('*.kicad_sch'):
 a=f.read_text().replace('revF','revG').replace('REV F0','REV G0').replace('(rev "F0")','(rev "G0")').replace('10n C0G','2n2 C0G')
 a=re.sub(r'("Reference" "R[1-4](?:2\d|3[0-5])"[^\n]*?"Value" )"1k"',r'\1"2k2"',a)
 if f.name.startswith('afe'):continue
 (p/f.name).write_text(a)
a=pathlib.Path('RevF/afe32-bench-revF.kicad_sch').read_text().replace('revF','revG').replace('REV F0','REV G0').replace('(rev "F0")','(rev "G0")')
lines=a.splitlines()
assert 'J5' in lines[12] and 'External development' in lines[53]
root=parse('\n'.join(lines[:11]+lines[57:]));rootuuid=un(get(root,'uuid')[1]);expected_root=[]
key='Connector_Generic:Conn_01x24';pinmaps[key]=loadlib(key);get(root,'lib_symbols').append(libs[key])
root.append(text(12,33,'TEENSY 4.1    /    USB end at pin 1 of both sockets',1.45,True))
maps={r['Teensy 4.1']:r['Net'] for r in csv.DictReader(open('RevF/usb-map.csv'))}
with open(p/'sockets.csv','w') as f:
 w=csv.writer(f);w.writerow(['Socket','Position','Module pin','Signal'])
 for ref,x,side,pins in [('J5',35,'Left',['GND',*range(13),'3V3',*range(24,33)]),('J7',79,'Right',['VIN','GND','3V3',*range(23,12,-1),'GND',*range(41,32,-1)])]:
  pm=add_symbol(key,ref,side+' socket',x,63,'Connector_PinSocket_2.54mm:PinSocket_1x24_P2.54mm_Vertical','Teensy 4.1 / USB at top')
  for i,t in enumerate(pins,1):
   n=maps.get(str(t),'NC');w.writerow([ref,i,t,n]);xx,yy=pm[str(i)][:2]
   if n=='NC':root.append(make(f'(no_connect (at {pt(xx,yy)}) (uuid "{uid()}"))'))
   else:connect(ref,pm,i,n,14)
   root.append(text(x+4,yy,str(t),1.05))
write(p/(project+'.kicad_sch'),root)
