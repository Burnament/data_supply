import io
import json
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from burnament_data import ranges as r
from burnament_data import commons as c


class Response(io.BytesIO):
    def __init__(self,data=b'',status=200,headers=None):
        super().__init__(data);self.status=status;self.headers=headers or {}


def server(monkeypatch, *, wrong=False, changed=False, weak=False, truncated=False):
    data=b'abcdefghij'
    def open(request,**kwargs):
        if request.get_method()=='HEAD': return Response(headers={'Content-Length':str(len(data)),'ETag':'W/"x"' if weak else '"x"'})
        start,end=map(int,request.headers['Range'].split('=')[1].split('-'))
        body=data[start:end+1]
        return Response(body[:-1] if truncated else body,status=200 if wrong else 206,
            headers={'Content-Range':f'bytes {start}-{end}/{len(data)}','ETag':'"y"' if changed else '"x"'})
    monkeypatch.setattr(r,'urlopen',open)


def test_range_seek_budget_and_identity(monkeypatch):
    server(monkeypatch)
    with r.RangeReader('https://example.invalid/object',max_bytes=8) as f:
        assert f.readable() and f.seekable() and f.tell()==0
        assert f.read(3)==b'abc'
        assert f.seek(-2,2)==8 and f.read()==b'ij' and f.read()==b''
        assert f.seek(0)==0
        with pytest.raises(ValueError,match='budget'): f.read(5)
        with pytest.raises(ValueError): f.seek(-1)
        with pytest.raises(ValueError): f.seek(0,9)
    with pytest.raises(ValueError): f.read(1)
    for url in ['http://example.invalid/a','https://example.invalid/a?key=x']:
        with pytest.raises(ValueError):r.RangeReader(url)


@pytest.mark.parametrize('kind',['wrong','changed','weak','truncated'])
def test_range_fail_closed(monkeypatch,kind):
    server(monkeypatch,**{kind:True})
    with pytest.raises(ValueError):
        with r.RangeReader('https://example.invalid/object') as f:f.read(1)


def test_remote_vase_reads_only_requested_event(monkeypatch):
    output=io.BytesIO()
    pq.write_table(pa.Table.from_pylist([dict(fire_id='a',slice_index=i,timestamp=f'2020-01-0{i+1}',vase_version='t',ring_area_km2=1.,cumulative_area_km2=float(i+1)) for i in range(3)]),output)
    class Remote(io.BytesIO):
        etag='"test"';transferred=1;size=len(output.getvalue())
        def __init__(self,url):super().__init__(output.getvalue())
    monkeypatch.setattr(r,'RangeReader',Remote)
    registered=c.source('fire-vase');registered['assets']['slices']['declared_size_bytes']=len(output.getvalue())
    monkeypatch.setattr(c,'source',lambda source:registered)
    result=c.vase_rows('a',remote=True,batch_size=1)
    assert len(result['rows'])==3 and result['receipt']['access']=='https-byte-range'
    with pytest.raises(ValueError):c.vase_rows('a',remote=True,limit=1)
