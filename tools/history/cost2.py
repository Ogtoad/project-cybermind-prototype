import csv
rows={r['item']:r for r in csv.DictReader(open('RevG/prices.csv'))}
url={k:'https'+v for k,v in {"v0":"://www.digikey.com/en/products/detail/3m/N2520-6002-RB/755179","u5":"://www.digikey.se/sv/products/detail/sparkfun-electronics/16996/13158152","s5":"://www.digikey.se/sv/products/detail/onsemi/SS14/965474","w1":"://www.digikey.se/sv/products/detail/3m/3365-20/3867388","t4":"://www.digikey.se/sv/products/detail/samtec-inc/TSW-106-07-G-S/1101321","u1":"://www.digikey.se/sv/products/detail/nexperia-usa-inc/2N7002-215/762973","t3":"://www.digikey.se/en/products/detail/3m/89120-0101/229693","s4":"://www.digikey.se/sv/products/detail/littelfuse-inc/0467-500NR/552311","v3":"://www.digikey.com/en/products/detail/abracon-llc/ASEM1-2-048MHZ-E/29263837","w0":"://www.digikey.se/en/products/detail/3m/89116-0101/229692"}.items()}
out=csv.writer(open('RevJ2/cost/inputs.csv','w'));out.writerow(['group','item','qty_each','currency','tiers','basis','link'])
for r in csv.DictReader(open('RevJ2/bom.csv')):
 n=r['Candidate MPN'];a=rows.get(n,{})
 t,b,l,c=a.get('tiers',''),('J1 carried estimate' if a.get('source') else 'allowance'),a.get('source',''),'SEK'
 if n=='ADS1299IPAG':b='DigiKey SE listing'
 for part,k,cur,price in [('N2520-6002-RB','v0','USD','1=2.40 10=2.041'),('TSW-106-07-G-S','t4','SEK','1=12'),('2N7002,215','u1','SEK','1=4'),('SS14','s5','SEK','1=5'),('0467.500NR','s4','SEK','1=20'),('ASEM1-2.048MHZ-E','v3','USD','1=3.27 10=2.861')]:
  if n==part:t,l,c,b=price,url[k],cur,'DigiKey USD listing' if cur=='USD' else 'allowance'
 assert t
 out.writerow(['PCB',n,r['Qty'],c,t,b,l or 'https://www.digikey.se/en/products/result?keywords='+n])
for n,amt,t,k in [('16996 Teensy headers',1,356.82,'u5'),('89120-0101',6,19.75,'t3'),('89116-0101',6,25,'w0'),('3365/20 cut length metres',1.8,100,'w1'),('labels backshell insulation per loom',6,15,''),('loom assembly and test',6,65,''),('printed base and lid',1,450,''),('hardware set',1,85,''),('JST lead and USB cable',1,110,'')]:
 out.writerow(['kit',n,amt,'SEK',f'1={t}','DigiKey SE listing' if k in ['u5','t3'] else 'allowance',url.get(k,'')])
