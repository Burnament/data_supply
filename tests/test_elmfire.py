import json
import sys

import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import shape
from elmfire_adapter.cli import extract, main


@pytest.fixture
def arrival(tmp_path):
    path = tmp_path / 'arrival.tif'
    values = np.array([[-9999, -9999, -9999, -9999], [-9999, 1, 2, -9999], [-9999, 3, 4, -9999], [-9999, -9999, -9999, -9999]], dtype='float32')
    with rasterio.open(path, 'w', driver='GTiff', width=4, height=4, count=1, dtype='float32', crs='EPSG:32613', transform=from_origin(500000, 4400000, 10, 10), nodata=-9999) as raster:
        raster.write(values, 1)
    return path


def test_extract_affine_units_and_edges(arrival):
    collection, report = extract(arrival, [60, 240], 'minutes')
    first, last = [shape(f['geometry']) for f in collection['features']]
    assert first.bounds == (500010, 4399980, 500020, 4399990)
    assert first.area == 100
    assert last.area == 400
    assert last.length == 80
    assert not any(s['touches_domain_boundary'] for s in report['snapshots'])
    assert len(report['source_files'][0]['sha256']) == 64


@pytest.mark.parametrize('times,units', [([0], 'minutes'), ([2, 1], 'seconds'), ([1], 'guess'), ([float('nan')], 'seconds')])
def test_reject_bad_import(arrival, times, units):
    with pytest.raises(ValueError):
        extract(arrival, times, units)


def test_missing_crs(tmp_path):
    path = tmp_path / 'bad.tif'
    with rasterio.open(path, 'w', driver='GTiff', width=1, height=1, count=1, dtype='float32', transform=from_origin(0, 10, 10, 10)) as raster:
        raster.write(np.array([[1]], dtype='float32'), 1)
    with pytest.raises(ValueError, match='CRS'):
        extract(path, [1], 'seconds')


def test_import_cli(arrival, tmp_path, monkeypatch):
    output = tmp_path / 'stage'
    monkeypatch.setattr(sys, 'argv', ['elmfire', str(arrival), str(output), '--arrival-units', 'seconds', '--times-s', '4'])
    main()
    assert json.loads((output / 'import-report.json').read_text())['arrival_units'] == 'seconds'
    with pytest.raises(FileExistsError):
        main()


@pytest.mark.parametrize('kind', ['hole', 'disconnected'])
def test_polygon_topology_and_edge_detection(tmp_path, kind):
    values = np.ones((5, 5), dtype='float32') if kind == 'hole' else np.full((5, 5), -9999, dtype='float32')
    if kind == 'hole':
        values[2, 2] = -9999
    else:
        values[1, 1] = values[3, 3] = 1
    path = tmp_path / 'topology.tif'
    with rasterio.open(path, 'w', driver='GTiff', width=5, height=5, count=1, dtype='float32', crs='EPSG:32613', transform=from_origin(500000, 4400000, 10, 10), nodata=-9999) as raster:
        raster.write(values, 1)
    collection, report = extract(path, [1], 'seconds')
    polygon = shape(collection['features'][0]['geometry'])
    if kind == 'hole':
        assert polygon.area == 2400 and polygon.length == 240
        assert len(polygon.interiors) == 1
        assert report['snapshots'][0]['touches_domain_boundary']
    else:
        assert polygon.geom_type == 'MultiPolygon'
        assert polygon.area == 200 and polygon.length == 80
        assert not report['snapshots'][0]['touches_domain_boundary']
