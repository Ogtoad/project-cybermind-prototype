"""Small-signal differential RC and ideal sinc^3 baseband. Rs is per leg."""
from math import pi,log10,sqrt,sin
import csv,sys
out=csv.writer(sys.stdout)
out.writerow(['revision','Rs_ohm_per_leg','RC_fc_Hz','frequency_Hz','RC_dB','sinc3_dB','combined_dB','flat_resistor_uVrms_1500Hz','filtered_resistor_uVrms_1500Hz'])
def sinc(x):return sin(x)/x if x else 1
for rev,r,c in [('E',6400,4.7e-9),('F',4000,10e-9)]:
 for source in (0,50,1000,5000,10000):
    fc=1/(2*pi*(r+2*source)*c)
    def gain(f):return 1/sqrt(1+(f/fc)**2)
    def digital(f):return abs(sinc(pi*f/8000)/sinc(pi*f/1024000))**3
    density=4*1.380649e-23*300*r
    bandwidth=sum((gain(i+.5)*digital(i+.5))**2 for i in range(1500))
    for f in (50,500,1000,1500,2096,4000):
        out.writerow([rev,source,round(fc,2),f,*[round(20*log10(y),4) for y in (gain(f),digital(f),gain(f)*digital(f))],round(1e6*sqrt(density*1500),4),round(1e6*sqrt(density*bandwidth),4)])
