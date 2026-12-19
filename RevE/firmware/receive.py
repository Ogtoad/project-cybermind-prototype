"""Read binary packets from a file or stdin. Diagnostics go to stderr."""
import argparse, csv, struct, sys, zlib

def records(src,report):
    buf=bytearray()
    last=None
    skipped=0
    while True:
        chunk=src.read1(16384)
        if not chunk:break
        buf.extend(chunk)
        pos=0
        while len(buf)-pos>=124:
            i=buf.find(b'E32',pos)
            if i<0:i=len(buf)-2
            skipped+=i-pos
            pos=i
            if len(buf)-pos<124:break
            packet=buf[pos:pos+124]
            mode=packet[3]-48
            if mode not in range(3) or zlib.crc32(packet[:120])!=struct.unpack_from('<I',packet,120)[0]:
                pos+=1
                skipped+=1
                continue
            if skipped:report(f'discarded {skipped} bytes')
            skipped=0
            pos+=124
            seq,tick=struct.unpack_from('<II',packet,4)
            if last is not None:
                m,s,t=last
                if m!=mode or seq!=(s+1)&0xffffffff:report(f'discontinuity {m}/{s} to {mode}/{seq}')
                elif not 7200<=((tick-t)&0xffffffff)<=8800:report(f'timing error at {seq}')
            last=mode,seq,tick
            if any(packet[k]>>4!=12 for k in range(12,120,27)):
                report(f'bad status at {seq}')
                continue
            yield packet
        del buf[:pos]
    if buf or skipped:report(f'{len(buf)+skipped} trailing bytes')

def row(p):
    data=[p[3]-48,*struct.unpack_from('<II',p,4)]
    for k in range(12,120,27):
        data.extend(int.from_bytes(p[j:j+3],'big',signed=True) for j in range(k+3,k+27,3))
    return data

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('file',nargs='?',type=argparse.FileType('rb'),default=sys.stdin.buffer)
    ap.add_argument('--csv',action='store_true')
    args=ap.parse_args()
    errors=count=0
    def issue(s):
        global errors
        errors+=1
        if errors<=20:print(s,file=sys.stderr)
    out=csv.writer(sys.stdout)
    if args.csv:out.writerow(['mode','seq','cycles']+[f'ch{i}' for i in range(1,33)])
    for p in records(args.file,issue):
        count+=1
        if args.csv:out.writerow(row(p))
    print(f'{count} valid packets, {errors} issues',file=sys.stderr)
    sys.exit(int(bool(errors) or not count))
