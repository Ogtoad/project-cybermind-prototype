"""Small-signal differential RC only. Both source legs assumed equal."""
from math import pi,log10,sqrt
import csv,sys
out=csv.writer(sys.stdout)
out.writerow(['source_ohm_per_leg','corner_Hz','frequency_Hz','gain_dB','resistors_only_uVrms_flat_0_to_1500Hz_300K'])
for source in (0,50,1000,5000,10000):
    fc=1/(2*pi*(6400+2*source)*4.7e-9)
    for f in (50,500,1000,1500,4000,8000,16000,512000):
        out.writerow([source,round(fc,2),f,round(-10*log10(1+(f/fc)**2),4),round(1e6*sqrt(4*1.380649e-23*300*6400*1500),4)])
