import csv,os,math,json
from pathlib import Path
os.chdir(Path(__file__).parent)
a=json.load(open('assumptions.json'))
inputs=list(csv.DictReader(open('inputs.csv')))
details=csv.writer(open('lines.csv','w'));details.writerow(['boards','item','qty','each_SEK','sum_SEK'])
summary=csv.writer(open('budget.csv','w'));summary.writerow(['qty','board_parts','PCB_lot','assembly_lot','kit_lot','logistics','lot','each','low_each','high_each','ADC_share_of_PCB_parts_pct'])
for count,pcb in a['PCB_lot_SEK'].items():
 n=int(count);s={'PCB':0,'kit':0}
 for r in inputs:
  qty=n*float(r['qty_each']);tier=[tuple(map(float,x.split('='))) for x in r['tiers'].split()]
  price=max((minimum,p) for minimum,p in tier if qty>=minimum)[1]*a['fx'][r['currency']]
  if r['item']=='ADS1299IPAG':adc=price*qty
  s[r['group']]+=price*qty
  details.writerow([n,r['item'],round(qty,3),round(price,5),round(price*qty,2)])
 pop=a['setup']+n*(a['smd']*541+a['tht']*11+a['inspection'])
 f=a['freight'];total=sum(s.values())+pcb+pop+f
 uncertainty=.10*s['PCB']+.35*(pcb+pop+s['kit']+f)
 result=[n,s['PCB'],pcb,pop,s['kit'],f,total,total/n,(total-uncertainty)/n,(total+uncertainty)/n,100*adc/s['PCB']]
 print([round(x,2) for x in result]);summary.writerow([round(x,2) for x in result])
