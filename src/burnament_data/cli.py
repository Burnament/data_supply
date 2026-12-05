"""Inspect the catalog, plan bounded reads, or explicitly export one reference."""
import argparse
import json
from pathlib import Path
from .commons import catalog, requirements, plan, vase_rows, fired_sequence, discover_terrain


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('catalog')
    req = sub.add_parser('requirements'); req.add_argument('--model', required=True)
    p = sub.add_parser('plan'); p.add_argument('--source', required=True); p.add_argument('--event')
    p.add_argument('--bbox', nargs=4, type=float)
    v = sub.add_parser('vase'); v.add_argument('--event', required=True); v.add_argument('--limit',type=int,default=1000); v.add_argument('--remote',action='store_true')
    f = sub.add_parser('fired'); f.add_argument('--event', required=True); f.add_argument('--epsg',type=int,required=True)
    f.add_argument('--output',type=Path,required=True)
    t = sub.add_parser('terrain'); t.add_argument('--bbox',nargs=4,type=float,required=True); t.add_argument('--limit',type=int,default=2)
    args = parser.parse_args(argv)
    if args.command == 'catalog': result = catalog()
    elif args.command == 'requirements': result = dict(model_id=args.model, groups=requirements(args.model))
    elif args.command == 'plan': result = plan(args.source,event_id=args.event,bbox=args.bbox)
    elif args.command == 'vase': result = vase_rows(args.event,limit=args.limit,remote=args.remote)
    elif args.command == 'terrain': result = discover_terrain(args.bbox,limit=args.limit)
    else:
        if args.output.exists(): raise FileExistsError('Choose a fresh reference export directory')
        result = fired_sequence(args.event,epsg=args.epsg)
        args.output.mkdir(parents=True)
        (args.output/'perimeters.geojson').write_text(json.dumps(result['collection'],allow_nan=False)+'\n')
        (args.output/'receipt.json').write_text(json.dumps(result['receipt'],indent=2)+'\n')
        result = result['receipt']
    print(json.dumps(result,indent=2,allow_nan=False))


if __name__ == '__main__': main()
