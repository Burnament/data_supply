import copy
import json
from pathlib import Path

import pytest
from firebench.exchange import execute, verify_return, validate_request, safe_path

ROOT = Path(__file__).parents[1]


@pytest.fixture
def request_data():
    return json.loads((ROOT / 'examples/request.json').read_text())


def run(request, output):
    return execute(request, ROOT, output, request['target_repository'], request['target_commit'])


def test_round_trip(request_data, tmp_path):
    receipt = run(request_data, tmp_path / 'bundle')
    assert verify_return(request_data, tmp_path / 'bundle') == receipt


@pytest.mark.parametrize('key,value', [('target_commit', '1' * 40), ('target_repository', 'Burnament/other'), ('run_id', 'other'), ('snapshot_times_s', [1, 2])])
def test_worker_rejects_mismatch(request_data, tmp_path, key, value):
    repository, commit = request_data['target_repository'], request_data['target_commit']
    request_data[key] = value
    with pytest.raises(ValueError):
        execute(request_data, ROOT, tmp_path / 'bundle', repository, commit)
    assert not (tmp_path / 'bundle').exists()


@pytest.mark.parametrize('times', [[60, 0], [0, 0], [float('inf')]])
def test_bad_cadence(request_data, times):
    request_data['snapshot_times_s'] = times
    with pytest.raises(ValueError):
        validate_request(request_data)


def test_path_escape(tmp_path):
    with pytest.raises(ValueError):
        safe_path(ROOT, str(tmp_path / 'absent'))
    (tmp_path / 'escape').symlink_to(ROOT / 'examples/run.json')
    with pytest.raises(ValueError):
        safe_path(tmp_path / 'root', '../escape')


@pytest.mark.parametrize('change', ['file', 'receipt', 'inventory', 'metrics', 'qa', 'count', 'cadence'])
def test_return_rejection(request_data, tmp_path, change):
    from firebench.exchange import digest
    bundle = tmp_path / 'bundle'
    run(request_data, bundle)
    receipt = json.loads((bundle / 'receipt.json').read_text())
    if change == 'file':
        (bundle / 'metrics.csv').write_text('tampered')
    elif change == 'receipt':
        receipt['worker_commit'] = '2' * 40
    elif change == 'inventory':
        receipt['files']['unexpected'] = '0' * 64
    elif change == 'metrics':
        p = bundle / 'metrics.csv'
        p.write_text(p.read_text().replace('10000.0', '99999.0'))
        receipt['files']['metrics.csv'] = digest(p)
    elif change in ('qa', 'count'):
        p = bundle / 'qa.json'
        qa = json.loads(p.read_text())
        qa['status' if change == 'qa' else 'snapshots'] = 'failed' if change == 'qa' else 999
        p.write_text(json.dumps(qa))
        receipt['files']['qa.json'] = digest(p)
    else:
        request_data['snapshot_times_s'] = [1, 2]
        receipt['request'] = copy.deepcopy(request_data)
        from firebench.exchange import request_digest
        receipt['request_sha256'] = request_digest(request_data)
    (bundle / 'receipt.json').write_text(json.dumps(receipt))
    with pytest.raises(ValueError):
        verify_return(request_data, bundle)


def test_exchange_cli(request_data, tmp_path, monkeypatch):
    import sys
    from firebench.exchange import main
    request_path = tmp_path / 'request.json'
    request_path.write_text(json.dumps(request_data))
    output = tmp_path / 'bundle'
    monkeypatch.setattr(sys, 'argv', ['exchange', str(request_path), str(output), '--root', str(ROOT), '--repository', request_data['target_repository'], '--commit', request_data['target_commit']])
    main()
    assert verify_return(request_data, output)['status'] == 'completed'


def test_table_shape_rejected(request_data, tmp_path):
    from firebench.exchange import digest
    bundle = tmp_path / 'bundle'
    receipt = run(request_data, bundle)
    path = bundle / 'metrics.csv'
    path.write_text(path.read_text().splitlines()[0] + '\n')
    receipt['files']['metrics.csv'] = digest(path)
    (bundle / 'receipt.json').write_text(json.dumps(receipt))
    with pytest.raises(ValueError, match='shape'):
        verify_return(request_data, bundle)
