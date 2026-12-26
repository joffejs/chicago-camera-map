"""Download the latest camera locations from the City of Chicago Data Portal.

Writes data/cameras.json (compact rows: address, approaches, lat, lon, go-live date),
re-derives data/streets.json, and stamps data/meta.json with today's date.
Run from the repo root:  python scripts/fetch_data.py && python build.py
"""
import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from derive_streets import derive  # noqa: E402

DATA = Path(__file__).resolve().parent.parent / "data"
BASE = "https://data.cityofchicago.org/resource/{}.json?$limit=5000"


def get(dataset):
    req = urllib.request.Request(BASE.format(dataset), headers={"User-Agent": "chicago-camera-map"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def approaches(row):
    return "/".join(row[k] for k in ("first_approach", "second_approach", "third_approach") if row.get(k))


def compact(rows, address_key):
    out = []
    for row in rows:
        if not row.get("latitude") or not row.get("longitude"):
            continue
        out.append([row[address_key].strip(), approaches(row), round(float(row["latitude"]), 5),
                    round(float(row["longitude"]), 5), (row.get("go_live_date") or "")[:10]])
    return sorted(out, key=lambda r: r[0])


def main():
    meta = json.loads((DATA / "meta.json").read_text())
    speed = compact(get(meta["speed_dataset"]), "address")
    red = compact(get(meta["red_light_dataset"]), "intersection")
    if len(speed) < 100 or len(red) < 100:
        sys.exit(f"Refusing to write: only {len(speed)} speed and {len(red)} red-light rows came back")
    cameras = {"s": speed, "r": red}
    old = json.loads((DATA / "cameras.json").read_text())
    (DATA / "cameras.json").write_text(json.dumps(cameras, separators=(",", ":")))
    (DATA / "streets.json").write_text(json.dumps(derive(cameras)))
    if cameras != old:
        meta["updated"] = date.today().isoformat()
        (DATA / "meta.json").write_text(json.dumps(meta) + "\n")
    print(f"{len(speed)} speed cameras, {len(red)} red-light cameras; changed: {cameras != old}")


if __name__ == "__main__":
    main()
