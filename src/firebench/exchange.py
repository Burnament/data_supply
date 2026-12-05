"""Versioned requests and verified result envelopes, independent of transport."""
import argparse
import csv
import hashlib
import json
import math
from importlib.resources import files
from pathlib import Path
from tempfile import TemporaryDirectory

from jsonschema import Draft202012Validator, FormatChecker
from .cli import normalize

BUNDLE_FILES = ('manifest.json', 'perimeters.geojson', 'metrics.csv', 'qa.json')


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def request_digest(request):
    return hashlib.sha256(json.dumps(request, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def validate_request(request):
    schema = json.loads(files('firebench').joinpath('schemas/request.schema.json').read_text())
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(request)
    times = request['snapshot_times_s']
    if len(times) != len(set(times)) or times != sorted(times) or any(not math.isfinite(t) for t in times):
        raise ValueError('Snapshot times must be finite, unique and sorted')


def safe_path(root, relative):
    root = Path(root).resolve()
    path = (root / relative).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError('Input must be an existing file inside the model checkout')
    return path


def check_identity(request, manifest):
    for key in ('run_id', 'model_id', 'scenario_id'):
        if manifest[key] != request[key]:
            raise ValueError(f'Result {key} does not match request')


def execute(request, root, output, repository, commit):
    """Normalize a prepared adapter output; this action does not run a simulator."""
    validate_request(request)
    if repository != request['target_repository'] or commit != request['target_commit']:
        raise ValueError('Worker repository/commit differs from the admin request')
    manifest_path = safe_path(root, request['manifest_path'])
    perimeters_path = safe_path(root, request['perimeters_path'])
    check_identity(request, json.loads(manifest_path.read_text()))
    # Check cadence before creating the immutable result directory.
    collection = json.loads(perimeters_path.read_text())
    if sorted(f['properties']['time_s'] for f in collection['features']) != request['snapshot_times_s']:
        raise ValueError('Result snapshot times do not match request')
    normalize(manifest_path, perimeters_path, output)
    receipt = {
        'schema_version': '1.0.0', 'request': request,
        'request_sha256': request_digest(request), 'worker_repository': repository,
        'worker_commit': commit, 'status': 'completed',
        'files': {name: digest(Path(output) / name) for name in BUNDLE_FILES},
    }
    (Path(output) / 'receipt.json').write_text(json.dumps(receipt, indent=2, allow_nan=False) + '\n')
    return receipt


def verify_return(request, bundle):
    """Verify identity, checksums and recomputed metrics before admin acceptance."""
    validate_request(request)
    bundle = Path(bundle)
    receipt = json.loads((bundle / 'receipt.json').read_text())
    if (receipt['schema_version'] != '1.0.0' or receipt['status'] != 'completed'
            or receipt['request'] != request or receipt['request_sha256'] != request_digest(request)
            or receipt['worker_repository'] != request['target_repository']
            or receipt['worker_commit'] != request['target_commit']):
        raise ValueError('Receipt does not match the pinned request')
    if set(receipt['files']) != set(BUNDLE_FILES):
        raise ValueError('Receipt has an unexpected file inventory')
    for name in BUNDLE_FILES:
        if receipt['files'][name] != digest(bundle / name):
            raise ValueError(f'Checksum mismatch: {name}')
    manifest = json.loads((bundle / 'manifest.json').read_text())
    check_identity(request, manifest)
    qa = json.loads((bundle / 'qa.json').read_text())
    if qa['status'] != 'passed':
        raise ValueError('Worker QA did not pass')
    with TemporaryDirectory() as temp:
        expected = normalize(bundle / 'manifest.json', bundle / 'perimeters.geojson', Path(temp) / 'check')
        with (bundle / 'metrics.csv').open(newline='') as stream:
            reader = csv.DictReader(stream)
            columns = reader.fieldnames
            actual = list(reader)
        if columns != list(expected[0]) or len(actual) != len(expected):
            raise ValueError('Metric table shape differs from geometry')
        numeric = {'replicate', 'time_s', 'area_m2', 'perimeter_m', 'perimeter_area_ratio_m_inv'}
        for observed, calculated in zip(actual, expected):
            for key, value in calculated.items():
                if key == 'geometry_sha256':
                    value = digest(bundle / 'perimeters.geojson')
                mismatch = float(observed[key]) != value if key in numeric else observed[key] != str(value)
                if mismatch:
                    raise ValueError(f'Metric mismatch: {key}')
        if [row['time_s'] for row in expected] != request['snapshot_times_s'] or qa['snapshots'] != len(expected):
            raise ValueError('Snapshot cadence/count differs from request')
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('request')
    parser.add_argument('output')
    parser.add_argument('--root', default='.')
    parser.add_argument('--repository', required=True)
    parser.add_argument('--commit', required=True)
    args = parser.parse_args()
    execute(json.loads(Path(args.request).read_text()), args.root, args.output, args.repository, args.commit)


if __name__ == '__main__':
    main()
