"""Engineering bounds and ideal logic tests. Time and impedance figures are models."""
import math,csv,itertools
def write(name,cols,rows):
 with open('checks/'+name+'.csv','w') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(cols.split());w.writerows(rows)
cases=[]
for name,rt in [('A5V',110000),('D3V3',66500),('CTRL3',66500)]:
 f=[]
 for a,b,v,i in itertools.product([-1,1],repeat=4):
  top=rt*(1+.001*a);bot=10000*(1+.001*b)
  f.append(.405*(1+.02*v)*(1+top/bot)+i*25e-9*top)
 cases.append([name,rt,10000,*[round(x,5) for x in [.405*(1+rt/10000),min(f),max(f),max(f)*1.03]]])
write('thresholds','rail Rtop Rbottom nominal_V low_trip_V high_trip_V upper_release_screen_V',cases)
# Enabled only on a fresh edge while all supervised conditions are valid.
for state,armed,allow,a,d,c in itertools.product([False,True],repeat=6):
 valid=allow and a and d and c
 q=(state or armed) if valid else False
 assert not q or valid
 if not valid:
  assert not q
  restored_without_clock=q
  assert not restored_without_clock
 assert q==(all((allow,a,d,c)) and (state or armed))
print('64 ideal latch states. Timing, ramp behavior and PCB logic require scope tests.')
z=[]
for w,h,t,er in itertools.product([.14,.16,.18],[.09,.10,.11],[.030,.035,.040],[3.95,4.15,4.35]):
 z.append([w,h,t,er,round(87/math.sqrt(er+1.41)*math.log(5.98*h/(.8*w+t)),2)])
write('outer_microstrip','width_mm dielectric_mm copper_mm Dk proxy_ohms',z)
paths=list(csv.DictReader(open('checks/paths.csv')))
rows=[]
for bus in 'AB':
 leg=sum(float(r['guard_mm'])+float(r['receiver_total_mm']) for r in paths if r['net'] in ('SCLK_'+bus,'MISO_'+bus))
 for f in (10,12,15):
  for load in (0,3,6):
   rows.append([bus,f,round(leg,3),round(leg*.006,4),load,round(500/f-17-leg*.006-load,3)])
write('spi','bus MHz length_proxy_mm flight_ns extra_path_scenario_ns remainder_before_MCU_setup_ns',rows)
print('Outer layer range',min(r[-1] for r in z),max(r[-1] for r in z),'nominal',z[40][-1])
