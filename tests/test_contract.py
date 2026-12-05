import copy
import csv
import json
import sys
from pathlib import Path

import pytest
from jsonschema import ValidationError
from firebench.cli import COLUMNS, main, normalize, validate_manifest

ROOT = Path(__file__).parents[1]


@pytest.fixture
def manifest():
    return json.loads((ROOT / 'examples/run.json').read_text())


def test_manifest(manifest):
    validate_manifest(manifest)


@pytest.mark.parametrize('field,value', [('schema_version', '2'), ('seed', -1), ('container_image', 'image:latest'), ('created_at', 'yesterday'), ('git_commit', 'main')])
def test_reject_bad_manifest(manifest, field, value):
    manifest[field] = value
    with pytest.raises(ValidationError):
        validate_manifest(manifest)


def test_reject_duplicate_inputs(manifest):
    manifest['inputs'] *= 2
    with pytest.raises(ValueError, match='unique'):
        validate_manifest(manifest)


@pytest.mark.parametrize('code', [4326, 2263])
def test_reject_nonmetric_crs(manifest, code):
    manifest['measurement_crs']['code'] = code
    with pytest.raises(ValueError, match='metre'):
        validate_manifest(manifest)


def test_bundle(tmp_path):
    out = tmp_path / 'bundle'
    rows = normalize(ROOT / 'examples/run.json', ROOT / 'examples/perimeters.geojson', out)
    assert [r['area_m2'] for r in rows] == [10000, 40000, 90000]
    assert [r['perimeter_m'] for r in rows] == [400, 800, 1200]
    assert rows[0]['perimeter_area_ratio_m_inv'] == .04
    assert len(rows[0]['geometry_sha256']) == 64
    with (out / 'metrics.csv').open() as f:
        assert next(csv.reader(f)) == COLUMNS
    assert json.loads((out / 'qa.json').read_text())['snapshots'] == 3
    assert (out / 'manifest.json').read_bytes() == (ROOT / 'examples/run.json').read_bytes()
    with pytest.raises(FileExistsError):
        normalize(ROOT / 'examples/run.json', ROOT / 'examples/perimeters.geojson', out)


@pytest.mark.parametrize('change', ['empty', 'crs', 'duplicate', 'negative', 'boolean', 'nan', 'line', 'invalid'])
def test_reject_bad_geometry(tmp_path, change):
    collection = json.loads((ROOT / 'examples/perimeters.geojson').read_text())
    if change == 'empty':
        collection['features'] = []
    elif change == 'crs':
        collection['coordinate_reference_system']['code'] = 4326
    elif change == 'duplicate':
        collection['features'].append(copy.deepcopy(collection['features'][0]))
    elif change in ('negative', 'boolean', 'nan'):
        collection['features'][0]['properties']['time_s'] = {'negative': -1, 'boolean': True, 'nan': float('nan')}[change]
    elif change == 'line':
        collection['features'][0]['geometry'] = {'type': 'LineString', 'coordinates': [[0, 0], [1, 1]]}
    else:
        collection['features'][0]['geometry']['coordinates'] = [[[0, 0], [1, 1], [1, 0], [0, 1], [0, 0]]]
    source = tmp_path / 'source.json'
    source.write_text(json.dumps(collection))
    with pytest.raises(ValueError):
        normalize(ROOT / 'examples/run.json', source, tmp_path / 'out')
    assert not (tmp_path / 'out').exists()


def test_holes_multipolygon_and_time_sort(tmp_path):
    collection = json.loads((ROOT / 'examples/perimeters.geojson').read_text())
    polygon = [[[0, 0], [10, 0], [10, 10], [0, 10], [0, 0]], [[2, 2], [4, 2], [4, 4], [2, 4], [2, 2]]]
    collection['features'][0]['geometry'] = {'type': 'MultiPolygon', 'coordinates': [polygon]}
    collection['features'].reverse()
    source = tmp_path / 'source.json'
    source.write_text(json.dumps(collection))
    rows = normalize(ROOT / 'examples/run.json', source, tmp_path / 'out')
    assert rows[0]['time_s'] == 0
    assert rows[0]['area_m2'] == 96
    assert rows[0]['perimeter_m'] == 48


def test_cli(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, 'argv', ['firebench', 'validate', str(ROOT / 'examples/run.json')])
    main()
    monkeypatch.setattr(sys, 'argv', ['firebench', 'normalize', str(ROOT / 'examples/run.json'), str(ROOT / 'examples/perimeters.geojson'), str(tmp_path / 'out')])
    main()
    assert (tmp_path / 'out/metrics.csv').exists()
