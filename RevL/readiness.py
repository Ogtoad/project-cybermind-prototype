"""Reconcile J2 sourcing, L3 interconnect screen and the CMK1 transport."""
import csv,json,math,re
from pathlib import Path
root=Path('../RevJ2')
def read(p):
    return list(csv.DictReader((root/p).open()))
def save(p,columns,rows):
    with open('results/'+p+'.csv','w') as f:
        w=csv.writer(f,lineterminator="\n");w.writerow(columns.split());w.writerows(rows)
parts=read('bom.csv')
qty={r['Candidate MPN']:int(r['Qty']) for r in parts}
inputs=read('cost/inputs.csv')
assert len(qty)==len(parts) and qty=={r['item']:int(r['qty_each']) for r in inputs if r['group']=='PCB'}
refs=[x for r in parts for x in r['References'].split()]
assert len(refs)==len(set(refs))==sum(qty.values())==552
assert set(refs)=={r['Ref'] for r in read('placement.csv')}
assert sum(r.startswith('J') for r in refs)==11
ass=json.loads((root/'cost/assumptions.json').read_text())
def price(r,n):
    tiers=[tuple(map(float,s.split('='))) for s in r['tiers'].split()]
    count=n*float(r['qty_each'])
    return count*max(pair for pair in tiers if pair[0]<=count)[1]*ass['fx'][r['currency']]
costs=[]
for row in read('cost/budget.csv'):
    n=int(row['qty'])
    spend={r['item']:price(r,n) for r in inputs}
    assert abs(sum(spend.values())-float(row['kit_lot'])-float(row['board_parts']))<.02
    total=sum(spend.values())+ass['PCB_lot_SEK'][str(n)]+ass['setup']+ass['freight']+n*(541*ass['smd']+11*ass['tht']+ass['inspection'])
    assert abs(total-float(row['lot']))<.01
    costs.append([n,round(total/n,2),round(spend['ADS1299IPAG']/n,2),
                  round((total-spend['printed base and lid']-spend['hardware set'])/n,2)])
save('cost','units kit_each_SEK six_ADCs_SEK before_enclosure_and_hardware_SEK',costs)
src=Path('firmware/main.cpp').read_text()
assert 'sizeof(Frame)==228' in src and 'speed(1000000)' in src and 'speed(15000000)' in src
def realized(request):
    return 240e6/min(257,max(2,math.ceil(240e6/request)))
assert 8/realized(1e6)>4/2048000 and 3e-6>4/2048000
length={r['net']:float(r['sum_mm']) for r in read('copper.csv')}
budget=[]
for bus in 'AB':
    flight=.006*(length['/SCLK_'+bus]+length['/MISO_'+bus])
    for request in [10,12,15]:
        mhz=realized(request*1e6)/1e6
        left=500/mhz-17-flight
        for hz in [2000,4000,8000]:
            # 3x 27 bytes, 250 ns select lead, 3 us hold, 10 us overhead scenario.
            use=648/mhz+3*(.25+3)+10
            budget.append([bus,mhz,hz,round(flight,4),round(left,4),round(use,3),
                           round(1e6/hz-use-6,3),228*hz,1800*228*hz+228,256000/hz])
save('timing','bus MHz sps flight_proxy_ns half_cycle_remainder_ns read_scenario_us reserve_after_6us_us bytes_s bytes_30min queue_ms',budget)
print('PASS BOM, placement, price model and command timing screen')
