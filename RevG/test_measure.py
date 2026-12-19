from measure import *
import struct,io,zlib
buf=io.BytesIO()
for i in range(8000):
    raw=round((50+500*np.sin(2*np.pi*500*i/8000+0.2))*8388607*24/4500000)
    b=struct.pack('<4sII',b'F322',i,(0xffff0000+75000*i)%2**32)+4*(b'\xc0\0\0'+8*raw.to_bytes(3,'big',signed=True))
    buf.write(b+struct.pack('<I',zlib.crc32(b)))
buf.seek(0)
r=fit(read(buf),500,8000,1000)
assert r.shape==(32,5) and np.allclose(r[:,:4],[50,500,-6.0206,11.45916],atol=.02)
bad=bytearray(buf.getvalue());bad[888]^=128
try:read(io.BytesIO(bad))
except ValueError:pass
else:raise AssertionError
print('PASS | 32 synthetic tone fits, DC, phase, gain, rollover and corrupt packet rejection')
