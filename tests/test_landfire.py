import io
import json
import numpy as np
import pytest
from burnament_data import landfire


def test_numeric_request_and_size_bounds():
    url,w,h=landfire.window_request('FBFM40',[500000,4400000,500060,4400060],32613)
    assert (w,h)==(2,2) and 'RSP_NearestNeighbor' in url and 'renderingRule' in url and 'None' in url
    for layer,bounds,epsg,res in [('missing',[0,0,30,30],32613,30),('FBFM40',[0,0,30,30],4326,30),('FBFM40',[0,0,31,30],32613,30),('FBFM40',[0,0,90000,90000],32613,30),('FBFM40',[0,0,30,30],32613,10)]:
        with pytest.raises(ValueError):landfire.window_request(layer,bounds,epsg,res)


def test_numeric_window_and_receipt(monkeypatch):
    import rasterio
    from rasterio.io import MemoryFile
    from rasterio.transform import from_origin
    with MemoryFile() as memory:
        with memory.open(driver='GTiff',height=2,width=2,count=1,dtype='int16',crs='EPSG:32613',transform=from_origin(500000,4400060,30,30)) as ds:ds.write(np.full((2,2),101,dtype='int16'),1)
        raw=memory.read()
    monkeypatch.setattr(landfire,'urlopen',lambda *a,**k:io.BytesIO(raw))
    blob,array,receipt=landfire.fetch_window('FBFM40',[500000,4400000,500060,4400060],32613)
    assert np.all(array==101) and blob==raw and receipt['transferred_bytes']==len(raw)
    assert not receipt['whole_source_copied'] and receipt['public_redistribution']=='not-approved'


def test_response_cap(monkeypatch):
    monkeypatch.setattr(landfire,'urlopen',lambda *a,**k:io.BytesIO(b'x'*16000001))
    with pytest.raises(ValueError,match='16 MB'):landfire.fetch_window('FBFM40',[0,0,30,30],32613)
