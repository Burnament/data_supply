"""Validate run manifests and normalize projected perimeter snapshots."""
import argparse
import csv
import hashlib
import json
import math
from importlib.resources import files
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from shapely.geometry import shape, mapping
from pyproj import CRS

COLUMNS = ["schema_version", "run_id", "model_id", "scenario_id", "replicate", "time_s", "area_m2", "perimeter_m", "perimeter_area_ratio_m_inv", "geometry_uri", "geometry_sha256", "manifest_sha256"]


def validate_manifest(manifest):
    schema = json.loads(files("firebench").joinpath("schemas/run.schema.json").read_text())
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(manifest)
    crs = CRS.from_epsg(manifest["measurement_crs"]["code"])
    if not crs.is_projected or any(axis.unit_name != "metre" for axis in crs.axis_info):
        raise ValueError("Measurement CRS must be projected with metre axes")
    ids = [item["id"] for item in manifest["inputs"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Input IDs must be unique")


def normalize(manifest_path, geometry_path, output):
    """Read meter-based projected GeoJSON; emit RFC 7946-free native CRS results.

    Input and output coordinates use the manifest CRS, not longitude/latitude.
    This internal FeatureCollection intentionally uses a foreign CRS member.
    """
    manifest_bytes = Path(manifest_path).read_bytes()
    manifest = json.loads(manifest_bytes)
    validate_manifest(manifest)
    collection = json.loads(Path(geometry_path).read_text())
    if collection.get("type") != "FeatureCollection" or not collection.get("features"):
        raise ValueError("Expected a nonempty FeatureCollection")
    if collection.get("coordinate_reference_system") != manifest["measurement_crs"]:
        raise ValueError("Geometry CRS must match manifest measurement_crs")
    features, rows, times = [], [], set()
    for feature in collection["features"]:
        time = feature["properties"]["time_s"]
        if isinstance(time, bool) or not isinstance(time, (float, int)) or not math.isfinite(time) or time < 0 or time in times:
            raise ValueError("Snapshot times must be finite, nonnegative and unique")
        times.add(time)
        geometry = shape(feature["geometry"])
        if geometry.geom_type not in ("Polygon", "MultiPolygon") or geometry.is_empty or not geometry.is_valid:
            raise ValueError("Expected a valid nonempty Polygon or MultiPolygon")
        if not all(math.isfinite(v) for v in geometry.bounds) or not math.isfinite(geometry.area) or geometry.area <= 0:
            raise ValueError("Geometry must have finite coordinates and positive area")
        perimeter, area = geometry.length, geometry.area
        rows.append(dict(zip(COLUMNS, ["1.0.0", manifest["run_id"], manifest["model_id"], manifest["scenario_id"], manifest["replicate"], time, area, perimeter, perimeter / area, "perimeters.geojson", "", hashlib.sha256(manifest_bytes).hexdigest()])))
        features.append({"type": "Feature", "properties": {"run_id": manifest["run_id"], "time_s": time}, "geometry": mapping(geometry)})
    rows.sort(key=lambda row: row["time_s"])
    features.sort(key=lambda feature: feature["properties"]["time_s"])
    output = Path(output)
    if output.exists():
        raise FileExistsError("Use a new output directory to preserve existing runs")
    output.mkdir(parents=True)
    geometry_bytes = (json.dumps({"type": "FeatureCollection", "coordinate_reference_system": manifest["measurement_crs"], "features": features}, allow_nan=False) + "\n").encode()
    (output / "perimeters.geojson").write_bytes(geometry_bytes)
    for row in rows:
        row["geometry_sha256"] = hashlib.sha256(geometry_bytes).hexdigest()
    (output / "manifest.json").write_bytes(manifest_bytes)
    with (output / "metrics.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    (output / "qa.json").write_text(json.dumps({"status": "passed", "snapshots": len(rows), "checks": ["manifest", "crs_match", "unique_times", "valid_polygons", "positive_area"]}) + "\n")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate")
    validate.add_argument("manifest")
    command = sub.add_parser("normalize")
    command.add_argument("manifest")
    command.add_argument("perimeters")
    command.add_argument("output")
    args = parser.parse_args()
    if args.command == "validate":
        validate_manifest(json.loads(Path(args.manifest).read_text()))
    else:
        normalize(args.manifest, args.perimeters, args.output)


if __name__ == "__main__":
    main()
