"""Explicitly import archived ELMFIRE arrival rasters; never execute legacy scripts."""
import argparse
import hashlib
import json
import math
from pathlib import Path

from shapely.geometry import mapping, shape
from shapely.ops import unary_union


def extract(arrival_path, times_s, arrival_units):
    import numpy as np
    import rasterio
    from rasterio.features import shapes

    if arrival_units not in ('seconds', 'minutes', 'hours'):
        raise ValueError('Declare the arrival raster time units explicitly')
    if not times_s or times_s != sorted(set(times_s)) or any(not math.isfinite(t) or t < 0 for t in times_s):
        raise ValueError('Snapshot seconds must be finite, sorted, unique and nonnegative')
    factor = {'seconds': 1, 'minutes': 60, 'hours': 3600}[arrival_units]
    with rasterio.open(arrival_path) as raster:
        epsg = raster.crs.to_epsg() if raster.crs else None
        if not epsg or not raster.crs.is_projected or raster.crs.linear_units != 'metre':
            raise ValueError('Arrival raster needs a known projected metre EPSG CRS')
        if raster.count != 1:
            raise ValueError('Expected a single arrival-time band')
        arrival = raster.read(1, masked=True)
        valid = ~np.ma.getmaskarray(arrival) & np.isfinite(arrival.data) & (arrival.data >= 0)
        crs = {'authority': 'EPSG', 'code': epsg, 'units': 'metre', 'kind': 'projected'}
        features, snapshots = [], []
        for time in times_s:
            burned = valid & (arrival.data * factor <= time)
            if not burned.any():
                raise ValueError(f'No burned cells at {time} seconds; choose a supported first snapshot')
            geometries = [shape(g) for g, value in shapes(burned.astype('uint8'), mask=burned, transform=raster.transform, connectivity=4) if value == 1]
            polygon = unary_union(geometries)
            if not polygon.is_valid:
                raise ValueError('Polygonization produced invalid geometry; review the raster')
            edge = bool(burned[0].any() or burned[-1].any() or burned[:, 0].any() or burned[:, -1].any())
            features.append({'type': 'Feature', 'properties': {'time_s': time}, 'geometry': mapping(polygon)})
            snapshots.append({'time_s': time, 'burned_cells': int(burned.sum()), 'touches_domain_boundary': edge})
        sources = []
        for source in sorted(set(raster.files)):
            path = Path(source)
            sources.append({'name': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
        report = {'source_files': sources, 'arrival_units': arrival_units, 'nodata': str(raster.nodata),
                  'shape': list(raster.shape), 'affine': list(raster.transform),
                  'method': 'cell-edge polygonization, 4-connected; no smoothing; negative/nodata excluded',
                  'snapshots': snapshots, 'provenance_status': 'requires historical provenance review'}
    return {'type': 'FeatureCollection', 'coordinate_reference_system': crs, 'features': features}, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arrival')
    parser.add_argument('output', help='New staging directory; not a tournament run bundle')
    parser.add_argument('--arrival-units', choices=['seconds', 'minutes', 'hours'], required=True)
    parser.add_argument('--times-s', type=float, nargs='+', required=True)
    args = parser.parse_args()
    collection, report = extract(args.arrival, args.times_s, args.arrival_units)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=False)
    (output / 'perimeters.geojson').write_text(json.dumps(collection, allow_nan=False) + '\n')
    (output / 'import-report.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')


if __name__ == '__main__':
    main()
