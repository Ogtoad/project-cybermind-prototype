exec(open('../reviewJ.py').read().split("page(1,")[0].replace('RevJ1/',''))
page(3,'Clock and power review')
txt(42,138,'Routed copper length   /   mm summed per net after the 33 Ω resistor   /   branches included')
data={r['net']:r for r in csv.DictReader(open('copper.csv'))}
for j in range(6):
 y=191+j*49;n='/CLK'+str(j+1);r=data[n];length=float(r['sum_mm'])
 txt(43,y,n,16,navy,700);rect(145,y-17,6.3*length,21,teal);txt(772,y,r['sum_mm']+' mm',16);txt(938,y,r['vias']+' vias',16)
for j,(title,lines) in enumerate([('Common conversion clock',['Y1 → U7 → R1–R6 → six ADS1299 inputs.','B3 serves CLK3 and CLK6. B4 serves CLK4 and CLK5.','Measure CLK against START at every converter.','Confirm that no device starts one cycle late.']),('Power and return paths',['F.Cu   /   ground   /   signal   /   5 V   /   ground   /   B.Cu','3.3 V uses routed traces. Check the farthest load.','Inspect return paths where clock nets change layers.','Probe for ringing with both SPI buses active.'])]):
 x=45+j*560;txt(x,535,title,23,teal,700)
 for k,t in enumerate(lines):txt(x,578+29*k,t,17)
txt(45,743,'Net totals include pull resistor connections. Arrival times, noise and clock margins remain unmeasured.',16,red,700)
end('clock')
