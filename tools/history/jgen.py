s=open('ri.py').read()
block=s[s.index('z=copy.'):s.index("key='Connector_Generic:Conn_01x24'")]
t=block
for a,b in [('149.86,0','149.86,114.3'),('ADC 5 - AUX 33-40','ADC 6 - EEG 41-48'),('AFE5_AUX','AFE6_EEG'),('page "7"','page "8"'),('CLK5','CLK6'),('CS5','CS6'),('DRDY5','DRDY6'),('_B\'','_A\''),('ren(','ren6('),('U8','U9'),('J8','J11'),('>5','>6'),('AFE5 / REV I0 — AUX 33-40','AFE6 / REV I0 — EEG 41-48'),('+8)','+16)')]:t=t.replace(a,b)
s=s.replace(block,'base=b\n'+block+'b=base\n'+t)
for a,b in [('RevI','RevJ0'),('AFE40-I','AFE48-J0'),('I0','J0'),('AFE40','AFE48'),('SYNCHRONIZED 40','SYNCHRONIZED 48'),('40 differential','48 differential'),('Five independent','Six independent'),('A serves two ADCs and B serves three','three ADCs per bus'),('five 27','six 27'),('Sequential reads of','Parallel DMA target for'),('maps={17:',"maps={28:'CS6_N',29:'DRDY6_N',17:"),('for ref,x,nets in',"""pm=add_symbol('Device:R','R6','33',120,184,'Resistor_SMD:R_0603_1608Metric','Branch B3')
for i,n in enumerate(['B3','CLK6'],1):connect('R6',pm,i,n,3)
root.append(text(350,271,'SPI A   /   J11 detachable EEG phantom',1.45,True))
for ref,x,nets in"""),('B4 split at driver via R4 and R5.','B3 and B4 split via R3/R6 and R4/R5.'),('all five','all six'),('Read 1, 3, 2, 4, 5. Store in bank order.','A 1/2/6 and B 3/4/5. Store by bank.'),('J8    A01–A08, independent pairs','J8    AUX 01–08     J11    EEG 01–08'),('x,224','x,287'),('x,235','x,296'),('refs+= [ren(r)',"refs+= [ren6(r) for r in refs if ren6(r)!=r]+[ren(r)"),("refs.append('R5')","refs.extend(['R5','R6'])")]:s=s.replace(a,b)
open('rj.py','w').write(s)
