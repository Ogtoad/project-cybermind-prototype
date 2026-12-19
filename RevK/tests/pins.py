"""Cross-check compiled source constants against J2 connection tables."""
import csv, re
from pathlib import Path
src=Path('firmware/main.cpp').read_text()
def rows(name):
    with open(Path('../RevJ2')/name,newline='') as f:
        return list(csv.DictReader(f))
pins={r['Signal']:int(r['Module pin']) for r in rows('sockets.csv') if r['Module pin'].isdigit()}
for field,signals in [('cs',[f'CS{i}_N' for i in range(1,7)]),
                      ('drdy',[f'DRDY{i}_N' for i in range(1,7)]),
                      ('inputs',['TRIG_IN','DISPLAY_IN','IMU_IRQ','FORCE_RDY'])]:
    vals=re.search(field+r'\[\]=\{([0-9,]+)\}',src)[1]
    assert list(map(int,vals.split(',')))==[pins[s] for s in signals]
for field,signal in zip(['start','rst','pwd','run','mark'],['START','RESET_N','PWDN_N','RUN','MARK_OUT']):
    assert int(re.search(r'\b'+field+r'=(\d+)',src)[1])==pins[signal]
assert [pins[s+'_'+b] for b in 'AB' for s in ('MOSI','MISO','SCLK')]==[11,12,13,26,1,27]
table=rows('channels.csv')
assert len(table)==48
for i,r in enumerate(table):
    assert (int(r['channel']),r['chip'],int(r['local']),r['SPI'])==(i+1,['U1','U2','U3','U4','U8','U9'][i//8],i%8+1,'AABBBA'[i//8])
assert 'order[][2]={{0,2},{1,3},{5,4}}' in src
print('PASS J2 socket assignments, bank order and all 48 channel identities')
