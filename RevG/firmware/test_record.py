from io import BytesIO
from unittest.mock import patch
from record import record
with patch('record.time.monotonic',side_effect=[0,0,1,2,2]):
    dest=BytesIO()
    record(BytesIO(b'abc'*20000),dest,2)
    assert dest.getvalue()==b'abc'*20000
try:record(BytesIO(),BytesIO(),1)
except TimeoutError:pass
else:raise AssertionError
print("PASS raw recorder and timeout")
