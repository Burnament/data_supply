import io
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import struct

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import xarray as xr
from shapely.geometry import box, shape

from burnament_data import commons as c
from burnament_data import cli


def test_catalog_and_requirements():
    catalog = c.catalog()
    ids = {s['id'] for s in catalog['sources']}
    assert len(ids) == len(catalog['sources'])
    assert {'fire-vase', 'fired-daily', 'gridmet', '3dep', 'landfire-farsite-2016'} <= ids
    for m in ['elmfire','farsite','flammap-mtt','wise','spark','phoenix-rapidfire','cell2fire','wrf-sfire','cawfe','quic-fire','firetec','wfds']:
        assert 'terrain' in c.requirements(m)
    assert c.plan('fired-daily',event_id='123')['bulk_download'] is False
    assert c.plan('3dep',bbox=[0,0,1,1])['role'] == 'model-input'
    with pytest.raises(ValueError): c.plan('fired-daily')
    with pytest.raises(ValueError): c.plan('3dep')


@pytest.mark.parametrize('bbox', [[],[0,0,0,1],[-181,0,1,1],[0,0,10,10],[0,0,1,float('nan')]])
def test_bbox_limits(bbox):
    with pytest.raises(ValueError): c.bbox_check(bbox)


def test_local_binding_never_downloads(tmp_path,monkeypatch):
    monkeypatch.delenv('BURNAMENT_FIRE_VASE_LAKE',raising=False)
    with pytest.raises(ValueError,match='no download'): c.bound_asset('fire-vase','slices')
    monkeypatch.setenv('BURNAMENT_FIRE_VASE_LAKE',str(tmp_path))
    with pytest.raises(ValueError,match='existing file'): c.bound_asset('fire-vase','slices')
    s=c.source('fire-vase'); a=s['assets']['slices']; p=tmp_path/a['relative_path'];p.parent.mkdir(parents=True);p.write_bytes(b'xx')
    monkeypatch.setattr(c,'source',lambda source:s)
    with pytest.raises(ValueError,match='size'): c.bound_asset('fire-vase','slices')
    a['declared_size_bytes']=2
    assert c.bound_asset('fire-vase','slices') == p
    a['relative_path']='../outside'
    with pytest.raises(ValueError): c.bound_asset('fire-vase','slices')


def test_vase_predicate_batches_and_limits(tmp_path,monkeypatch):
    p=tmp_path/'slices.parquet'
    rows=[dict(fire_id=e,slice_index=i,timestamp=f'2020-01-0{i+1}',vase_version='test',ring_area_km2=1.,cumulative_area_km2=float(i+1)) for e in ['a','b'] for i in range(3)]
    pq.write_table(pa.Table.from_pylist(rows),p,row_group_size=2)
    monkeypatch.setattr(c,'bound_asset',lambda *args:p)
    result=c.vase_rows('a',batch_size=1)
    assert len(result['rows']) == 3 and {r['fire_id'] for r in result['rows']} == {'a'}
    assert len(result['receipt']['subset_sha256']) == 64
    with pytest.raises(ValueError,match='exceeds'): c.vase_rows('a',limit=1)
    with pytest.raises(ValueError,match='No rows'): c.vase_rows('absent')
    with pytest.raises(ValueError): c.vase_rows('',batch_size=0)


def gpkg(tmp_path):
    p=tmp_path/'daily.gpkg'
    with closing(sqlite3.connect(p)) as db:
        db.execute('create table gpkg_geometry_columns (table_name text,column_name text,srs_id integer)')
        db.execute("insert into gpkg_geometry_columns values ('daily','geom',4326)")
        db.execute('create table gpkg_spatial_ref_sys (srs_id integer,definition text)')
        db.execute("insert into gpkg_spatial_ref_sys values (4326,'EPSG:4326')")
        db.execute('create table daily (fid integer,id integer,date text,geom blob)')
        for i,day in enumerate(['2020-01-01','2020-01-03']):
            geometry=box(-105+i*.001,40,-104.999+i*.001,40.001)
            blob=b'GP'+bytes([0,1])+struct.pack('<i',4326)+geometry.wkb
            db.execute('insert into daily values (?,?,?,?)',(i,1,day,blob))
        db.commit()
    return p


def test_fired_accumulates_gaps_and_reprojects(tmp_path,monkeypatch):
    p=gpkg(tmp_path);before=p.read_bytes()
    monkeypatch.setattr(c,'bound_asset',lambda *args:p)
    r=c.fired_sequence('1',epsg=32613)
    a,b=r['collection']['features']
    assert b['properties']['time_s']==172800 and b['properties']['days_since_previous']==2
    assert shape(b['geometry']).covers(shape(a['geometry']))
    assert shape(b['geometry']).area > shape(a['geometry']).area
    assert p.read_bytes()==before
    with pytest.raises(ValueError): c.fired_sequence('x',epsg=32613)
    with pytest.raises(ValueError): c.fired_sequence('1',epsg=4326)
    with pytest.raises(ValueError): c.fired_sequence('2',epsg=32613)
    with pytest.raises(ValueError): c.fired_sequence('1',epsg=32613,max_rows=1)
    with closing(sqlite3.connect(p)) as db:
        db.execute("insert into gpkg_geometry_columns values ('other','geom',4326)"); db.commit()
    with pytest.raises(ValueError,match='single-layer'): c.fired_sequence('1',epsg=32613)


@pytest.mark.parametrize('blob',[b'bad',b'GP'+bytes([0,48])+b'0000',b'GP'+bytes([0,14])+b'0000'])
def test_reject_invalid_gpkg_header(blob):
    with pytest.raises(ValueError): c.gpkg_wkb(blob)


def test_discovery_bounded_no_pagination(monkeypatch):
    seen=[]
    def get(url): seen.append(url);return dict(features=[{'id':'a'},{'id':'b'}],links=[dict(rel='next',href='never')])
    monkeypatch.setattr(c,'get_json',get)
    assert c.discover_terrain([0,0,1,1],limit=1)==[{'id':'a'}]
    assert len(seen)==1
    with pytest.raises(ValueError): c.discover_terrain([0,0,1,1],limit=100)


def test_metadata_byte_cap(monkeypatch):
    class Response(io.BytesIO): pass
    monkeypatch.setattr(c,'urlopen',lambda *a,**k:Response(b'{"ok":true}'))
    assert c.get_json('https://example.invalid')['ok']
    monkeypatch.setattr(c,'urlopen',lambda *a,**k:Response(b'x'*2000001))
    with pytest.raises(ValueError): c.get_json('https://example.invalid')


def test_terrain_window_and_caps(monkeypatch):
    import rasterio
    from rasterio.io import MemoryFile
    from rasterio.transform import from_origin
    with MemoryFile() as mem:
        with mem.open(driver='GTiff',width=10,height=10,count=1,dtype='float32',crs='EPSG:4326',transform=from_origin(0,1,.1,.1)) as out:
            out.write(np.ones((10,10),dtype='float32'),1)
        monkeypatch.setattr(rasterio,'open',lambda href:mem.open())
        item=dict(collection='3dep-seamless',id='test',assets=dict(data=dict(href='https://example.invalid/test.tif')))
        array,receipt=c.read_terrain(item,[.2,.2,.4,.4])
        assert array.shape==(2,2) and not receipt['whole_source_copied']
        with pytest.raises(ValueError): c.read_terrain(item,[.2,.2,.4,.4],max_pixels=1)
        with pytest.raises(ValueError): c.read_terrain(item,[-.1,.2,.4,.4])
        with pytest.raises(ValueError): c.read_terrain(dict(item,collection='other'),[.2,.2,.4,.4])
        item['assets']['data']['href']='https://example.invalid/test?secret=1'
        with pytest.raises(ValueError): c.read_terrain(item,[.2,.2,.4,.4])


@pytest.mark.parametrize('descending',[True,False])
def test_weather_lazy_subset_and_close(monkeypatch,descending):
    days=np.array(['2020-01-01','2020-01-02','2020-01-03'],dtype='datetime64[ns]')
    latitude=[1.,.5,0.] if descending else [0.,.5,1.]
    ds=xr.Dataset({'wind':(('day','lat','lon'),np.ones((3,3,3)))},coords=dict(day=days,lat=latitude,lon=[0.,.5,1.]))
    closed=[];ds.set_close(lambda:closed.append(True))
    seen=[]
    def open_ds(url,**kwargs):seen.append((url,kwargs));return ds
    monkeypatch.setattr(xr,'open_dataset',open_ds)
    subset=c.open_weather('vs','2020-01-01','2020-01-02',[0,0,.6,.6])
    assert subset.sizes['day']==2 and subset.sizes['lat']==2
    assert seen[0][1]==dict(engine='pydap',chunks={},backend_kwargs={'timeout':20})
    subset.close();assert closed
    with pytest.raises(ValueError): c.open_weather('bad','2020-01-01','2020-01-02',[0,0,.6,.6])
    with pytest.raises(ValueError): c.open_weather('vs','2020-01-01','2020-03-02',[0,0,.6,.6])
    with pytest.raises(ValueError): c.open_weather('vs','2020-01-01','2020-01-02',[0,0,.6,.6],max_cells=1)


@pytest.mark.parametrize('command',[['catalog'],['requirements','--model','elmfire'],['plan','--source','fire-vase','--event','x'],['vase','--event','x'],['terrain','--bbox','0','0','1','1']])
def test_cli(command,monkeypatch,capsys):
    monkeypatch.setattr(cli,'vase_rows',lambda *a,**k:dict(rows=[]))
    monkeypatch.setattr(cli,'discover_terrain',lambda *a,**k:[])
    cli.main(command);json.loads(capsys.readouterr().out)


def test_cli_explicit_export_refuses_overwrite(tmp_path,monkeypatch):
    monkeypatch.setattr(cli,'fired_sequence',lambda *a,**k:dict(collection=dict(features=[]),receipt=dict(test=True)))
    args=['fired','--event','1','--epsg','32613','--output',str(tmp_path/'out')]
    cli.main(args)
    assert (tmp_path/'out/perimeters.geojson').is_file()
    with pytest.raises(FileExistsError): cli.main(args)
