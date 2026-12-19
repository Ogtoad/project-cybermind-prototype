import io,tempfile,contextlib
from simulator import *
check()
with tempfile.TemporaryDirectory() as d:
 p=d+'/tone'
 for f,v in [(10,1),(500,10),(1500,100)]:
  make(p,f,v,1)
  t,P,N=np.loadtxt(p+'-awg.csv',delimiter=',',skiprows=1).T
  assert np.allclose((P+N)/2,2.5) and np.isclose(np.ptp(P-N)*gain*5e5,v)
  raw=Path(p+'-synthetic.bin').read_bytes()
  for bank in range(1,5):
   s=io.StringIO()
   with contextlib.redirect_stdout(s):compare(io.BytesIO(raw),f,v,8000,bank)
   rows=list(csv.DictReader(io.StringIO(s.getvalue())))
   assert [int(r['channel']) for r in rows]==list(range(bank*8-7,bank*8+1))
  bad=bytearray(raw);bad[503]^=1
  try:read(io.BytesIO(bad))
  except ValueError:pass
  else:raise AssertionError
for board,n in [('fixture',7),('array',6)]:
 plots=[p for p in Path(board+'/CAM-review').glob('*.g*') if p.suffix!='.gbrjob']
 assert len(plots)==n and all(p.read_text().strip().endswith('M02*') for p in plots)
 print(board,len(plots),'Gerber plot end markers verified')
print('PASS | 3 synthetic levels, AWG tables, 4 bank mappings, corrupt packet rejection')
