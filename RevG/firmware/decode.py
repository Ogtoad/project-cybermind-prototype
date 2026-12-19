"""Decode the fixed-size SWD snapshot, preserving signed integer codes."""
import struct,sys,csv
from pathlib import Path
def decode(data):
    if len(data)!=237600: raise ValueError('Expected exactly 237600 bytes')
    magic,mode,count,result,hz,rate,ids,peak=struct.unpack_from('<8I',data)
    if magic!=0x44323341 or mode>2 or result!=1 or count!=2048 or hz!=64000000 or rate!=8000 or ids&0x1f1f1f1f!=0x1e1e1e1e or peak>=7200:
        raise ValueError(f'Invalid or incomplete burst: mode={mode}, result={result}, count={count}, IDs={ids:08x}, peak={peak}')
    rows=[]
    for i in range(count):
        off=32+116*i
        seq,t=struct.unpack_from('<II',data,off)
        if seq!=i or (i and not 7200<=((t-prev)&0xffffffff)<=8800):raise ValueError(f'Gap at {i}')
        prev=t
        groups=[data[off+8+k*27:off+35+k*27] for k in range(4)]
        if any(g[0]>>4!=12 for g in groups):raise ValueError(f'Bad status at {i}')
        rows.append([mode,i,t]+[g[:3].hex() for g in groups]+[int.from_bytes(g[j:j+3],'big',signed=True) for g in groups for j in range(3,27,3)])
    return rows
if __name__=='__main__':
    rows=decode(Path(sys.argv[1]).read_bytes())
    w=csv.writer(sys.stdout)
    w.writerow(['mode','index','cycles']+[f'status{i+1}' for i in range(4)]+[f'ch{i+1}' for i in range(32)])
    w.writerows(rows)
