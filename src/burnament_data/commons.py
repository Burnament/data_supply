"""Streaming-first adapters. Source arrays remain upstream; outputs are bounded."""
from datetime import date
from contextlib import closing
import hashlib
from importlib.resources import files
import json
import math
import os
from pathlib import Path
import sqlite3
import time
from urllib.request import Request, urlopen

from pyproj import CRS, Transformer
from shapely import from_wkb
from shapely.geometry import mapping
from shapely.ops import transform, unary_union


def catalog():
    return json.loads(files('burnament_data').joinpath('catalog/sources.json').read_text())


def source(source_id):
    return next(s for s in catalog()['sources'] if s['id'] == source_id)


def requirements(model_id):
    data = json.loads(files('burnament_data').joinpath('catalog/model-requirements.json').read_text())
    return data['common'] + data['model_additions'][model_id]


def bbox_check(bbox):
    if (len(bbox) != 4 or any(type(v) not in (int, float) or not math.isfinite(v) for v in bbox)
            or not -180 <= bbox[0] < bbox[2] <= 180 or not -90 <= bbox[1] < bbox[3] <= 90
            or (bbox[2]-bbox[0])*(bbox[3]-bbox[1]) > 4):
        raise ValueError('Use an increasing WGS84 event bbox of at most four square degrees')
    return list(bbox)


def plan(source_id, *, event_id=None, bbox=None):
    s = source(source_id)
    if s['adapter'] in ('vase', 'fired') and not event_id:
        raise ValueError('A single source-native event ID is required')
    if s['adapter'] in ('terrain', 'weather', 'landfire'):
        bbox_check(bbox or [])
    return dict(schema_version='1.0.0', source_id=source_id, adapter=s['adapter'],
                event_id=str(event_id) if event_id is not None else None, bbox=bbox,
                role=s['role'], bulk_download=False, status=s['status'],
                rights=s['license'], citation=s['citation'], materialization='none by default')


def bound_asset(source_id, asset):
    s = source(source_id)
    binding = os.environ.get(s['root_env'])
    if not binding:
        raise ValueError(f'Set {s["root_env"]} to an existing read-only lake mount; no download fallback')
    root = Path(binding).resolve()
    p = (root / s['assets'][asset]['relative_path']).resolve()
    if not p.is_relative_to(root) or not p.is_file():
        raise ValueError('Bound source must be an existing file inside its lake mount')
    if p.stat().st_size != s['assets'][asset]['declared_size_bytes']:
        raise ValueError('Source size differs from the registered archive; register the new version explicitly')
    return p


def receipt(source_id, selection, rows):
    s = source(source_id)
    content = json.dumps(rows, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    return dict(schema_version='1.0.0', source_id=source_id, source_version=s['version'],
                selection=selection, subset_sha256=hashlib.sha256(content).hexdigest(),
                source_hash_status='manifest-declared; not independently rehashed',
                catalog_entry_sha256=hashlib.sha256(json.dumps(s,sort_keys=True).encode()).hexdigest(),
                license=s['license'], citation=s['citation'], public_redistribution='not-approved',
                whole_source_copied=False)


def vase_rows(event_id, *, limit=1000, batch_size=128, remote=False):
    """One event, selected columns and bounded batches; remote reads have byte caps."""
    if not event_id or not 1 <= limit <= 10000 or not 1 <= batch_size <= 1000:
        raise ValueError('Specify one event and bounded row/batch limits')
    import pyarrow.dataset as ds
    columns = ['fire_id', 'slice_index', 'timestamp', 'vase_version', 'ring_area_km2', 'cumulative_area_km2']
    rows = []
    if remote:
        import pyarrow.parquet as pq
        import pyarrow.compute as pc
        from .ranges import RangeReader
        s = source('fire-vase')
        url = s['remote_base']+'/'+s['assets']['slices']['relative_path']
        with RangeReader(url) as handle:
            if handle.size != s['assets']['slices']['declared_size_bytes']:
                raise ValueError('Remote object size differs from the registered archive')
            for batch in pq.ParquetFile(handle).iter_batches(columns=columns,batch_size=batch_size,use_threads=False):
                rows.extend(batch.filter(pc.equal(batch.column('fire_id'),str(event_id))).to_pylist())
                if len(rows) > limit: raise ValueError('Event exceeds row limit; no truncated comparison returned')
            identity = dict(access='https-byte-range', etag=handle.etag, transferred_bytes=handle.transferred,
                            whole_source_size_bytes=handle.size)
    else:
        p = bound_asset('fire-vase', 'slices')
        before = (p.stat().st_size, p.stat().st_mtime_ns)
        scanner = ds.dataset(p, format='parquet').scanner(columns=columns,
            filter=ds.field('fire_id') == str(event_id), batch_size=batch_size,
            batch_readahead=1, fragment_readahead=1, use_threads=False)
        for batch in scanner.to_batches():
            rows.extend(batch.to_pylist())
            if len(rows) > limit: raise ValueError('Event exceeds row limit; no truncated comparison returned')
        if before != (p.stat().st_size, p.stat().st_mtime_ns):
            raise ValueError('Source changed during the read')
        identity = dict(access='existing-read-only-mount')
    if not rows: raise ValueError('No rows for that native Fire VASE event ID')
    rows.sort(key=lambda r: (r['timestamp'], r['slice_index']))
    return dict(rows=rows, receipt=receipt('fire-vase', dict(event_id=str(event_id), columns=columns), rows) | identity)


def gpkg_wkb(blob):
    """Decode the standard GeoPackage geometry header before reading WKB."""
    if len(blob) < 8 or blob[:2] != b'GP' or blob[2] != 0:
        raise ValueError('Invalid GeoPackage geometry header')
    flags = blob[3]
    envelope = (flags >> 1) & 7
    if envelope not in (0, 1, 2, 3, 4) or flags & 48:
        raise ValueError('Unsupported empty/extended GeoPackage geometry')
    offset = 8 + [0, 32, 48, 48, 64][envelope]
    return from_wkb(blob[offset:])


def quote(name):
    return '"' + name.replace('"', '""') + '"'


def fired_sequence(event_id, *, epsg, max_rows=1000):
    """Read one FIRED event and explicitly accumulate daily burned increments."""
    if not str(event_id).isdigit() or not 1 <= max_rows <= 10000:
        raise ValueError('Specify a numeric native FIRED event ID and a bounded row limit')
    target = CRS.from_epsg(epsg)
    if not target.is_projected or any(a.unit_name != 'metre' for a in target.axis_info):
        raise ValueError('Measurement CRS must be projected in metres')
    p = bound_asset('fired-daily', 'daily')
    before = (p.stat().st_size, p.stat().st_mtime_ns)
    started = time.monotonic()
    with closing(sqlite3.connect(p.as_uri()+'?mode=ro', uri=True)) as connection:
        connection.set_progress_handler(lambda: int(time.monotonic()-started > 20), 10000)
        tables = connection.execute('SELECT table_name, column_name, srs_id FROM gpkg_geometry_columns').fetchall()
        if len(tables) != 1:
            raise ValueError('Select a registered single-layer FIRED archive')
        table, geom_col, srs_id = tables[0]
        definition = connection.execute('SELECT definition FROM gpkg_spatial_ref_sys WHERE srs_id=?', (srs_id,)).fetchone()[0]
        project = Transformer.from_crs(CRS.from_user_input(definition), target, always_xy=True).transform
        sql = f'SELECT date, {quote(geom_col)} FROM {quote(table)} WHERE id=? ORDER BY date, fid LIMIT ?'
        records = connection.execute(sql, (int(event_id), max_rows+1)).fetchall()
    if not records or len(records) > max_rows:
        raise ValueError('Missing event or row limit exceeded; no partial reference returned')
    by_day = {}
    for stamp, blob in records:
        day = date.fromisoformat(stamp[:10])
        g = transform(project, gpkg_wkb(blob))
        if g.is_empty or not g.is_valid or g.geom_type not in ('Polygon', 'MultiPolygon'):
            raise ValueError('Invalid reference geometry; no silent repair')
        by_day.setdefault(day, []).append(g)
    origin = min(by_day)
    cumulative, features, previous = None, [], None
    for day, pieces in sorted(by_day.items()):
        increment = unary_union(pieces)
        cumulative = increment if cumulative is None else cumulative.union(increment)
        features.append(dict(type='Feature', properties=dict(event_id=str(event_id), observed_date=day.isoformat(),
            time_s=(day-origin).days*86400, days_since_previous=(day-previous).days if previous else None),
            geometry=mapping(cumulative)))
        previous = day
    if before != (p.stat().st_size, p.stat().st_mtime_ns):
        raise ValueError('Source changed during the read')
    collection = dict(type='FeatureCollection', coordinate_reference_system=dict(authority='EPSG', code=epsg,
        units='metre', kind='projected'), features=features)
    return dict(collection=collection, receipt=receipt('fired-daily', dict(event_id=str(event_id), epsg=epsg,
        time_origin='first observed calendar date; not physical ignition', operator='union-daily-increments-v1',
        missing_dates='retained as gaps'), collection))


def get_json(url):
    with urlopen(Request(url, headers={'User-Agent':'Burnament-data-commons/0.1'}), timeout=20) as response:
        raw = response.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError('Metadata response exceeds the bounded request limit')
    return json.loads(raw)


def discover_terrain(bbox, *, limit=2):
    from urllib.parse import urlencode
    bbox_check(bbox)
    if not 1 <= limit <= 10:
        raise ValueError('STAC discovery limit must be between 1 and 10')
    s = source('3dep')
    url = s['endpoint']+'/search?'+urlencode(dict(collections=s['collection'], bbox=','.join(map(str,bbox)), limit=limit))
    result = get_json(url)
    # Deliberately do not follow pagination or open source rasters during discovery.
    return result.get('features', [])[:limit]


def read_terrain(item, bbox, *, max_pixels=262144):
    """A bounded native-grid COG read; never resample or persist an entire DEM."""
    import rasterio
    from rasterio.windows import from_bounds
    from rasterio.warp import transform_bounds
    bbox_check(bbox)
    if item.get('collection') != '3dep-seamless' or not 1 <= max_pixels <= 1048576:
        raise ValueError('Use a 3DEP item and a pixel limit of at most 1048576')
    href = item['assets']['data']['href']
    if not href.startswith('https://') or '?' in href:
        raise ValueError('Use a canonical HTTPS asset URL; signing stays in memory')
    # Signing may be necessary on the host; never serialize the resulting SAS URL.
    if '.blob.core.windows.net/' in href:
        import planetary_computer
        access = planetary_computer.sign(href)
    else:
        access = href
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_TIMEOUT='20', GDAL_CACHEMAX=16*1024*1024):
        with rasterio.open(access) as src:
            bounds = transform_bounds('EPSG:4326', src.crs, *bbox)
            window = from_bounds(*bounds, transform=src.transform).round_offsets().round_lengths()
            if window.width <= 0 or window.height <= 0 or window.width*window.height > max_pixels:
                raise ValueError('Requested native terrain window exceeds pixel limit')
            if window.col_off < 0 or window.row_off < 0 or window.col_off+window.width > src.width or window.row_off+window.height > src.height:
                raise ValueError('Request crosses the selected tile boundary; select matching tiles explicitly')
            array = src.read(1, window=window, masked=True)
            return array, dict(source_id='3dep', item_id=item['id'], canonical_href=href,
                window=[window.col_off, window.row_off, window.width, window.height],
                crs=src.crs.to_string(), transform=list(src.window_transform(window)),
                subset_sha256=hashlib.sha256(array.filled(0).tobytes()+array.mask.tobytes()).hexdigest(),
                nodata=src.nodata, units='confirm from asset metadata', whole_source_copied=False)


def open_weather(variable, start, end, bbox, *, max_cells=100000):
    """Return an xarray subset lazily backed by OPeNDAP; caller closes it."""
    import xarray as xr
    bbox_check(bbox)
    first, last = date.fromisoformat(start), date.fromisoformat(end)
    allowed = {'vs','tmmx','tmmn','pr','rmin','rmax','fm100','fm1000','erc','bi','vpd','srad','th'}
    if variable not in allowed or first.year != last.year or not 0 <= (last-first).days <= 30 or not 1 <= max_cells <= 1000000:
        raise ValueError('Use an allowed variable, one year and at most 31 days with bounded cells')
    url = f'{source("gridmet")["endpoint"]}/{variable}/{variable}_{first.year}.nc'
    dataset = xr.open_dataset(url, engine='pydap', chunks={}, backend_kwargs={'timeout':20})
    try:
        def axis_slice(axis, low, high):
            return slice(low, high) if dataset[axis][0] < dataset[axis][-1] else slice(high, low)
        subset = dataset.sel(lon=axis_slice('lon',bbox[0],bbox[2]), lat=axis_slice('lat',bbox[1],bbox[3]), day=slice(start,end))
        if not subset.sizes or any(n == 0 for n in subset.sizes.values()) or math.prod(subset.sizes.values()) > max_cells:
            raise ValueError('Empty or excessive weather subset')
        subset.attrs['burnament_source_url'] = url
        subset.attrs['burnament_access'] = 'lazy-opendap; no source file persisted'
        subset.set_close(dataset.close)
        return subset
    except Exception:
        dataset.close()
        raise
