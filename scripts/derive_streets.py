"""Derive straight major-street lines for the basemap from the camera addresses.

Each camera address like "2409 W 55th St" sits on a known street. Fitting a line through
the cameras on each major street gives its position; streets with no cameras fall back to
Chicago's address grid (800 address numbers per mile, with the shorter blocks south of
Madison near downtown).

E-W streets are stored as [label, a, b, address] with lat = a + b * lon.
N-S streets are stored as [label, a, b, address] with lon = a + b * lat.
"""
import json
import re
from pathlib import Path

import numpy as np

EW = [("Howard", ["Howard"], 7600), ("Touhy", ["Touhy"], 7200), ("Devon", ["Devon"], 6400),
      ("Peterson", ["Peterson"], 6000), ("Bryn Mawr", ["Bryn Mawr"], 5600), ("Foster", ["Foster"], 5200),
      ("Lawrence", ["Lawrence"], 4800), ("Montrose", ["Montrose"], 4400), ("Irving Park", ["Irving"], 4000),
      ("Addison", ["Addison"], 3600), ("Belmont", ["Belmont"], 3200), ("Diversey", ["Diversey"], 2800),
      ("Fullerton", ["Fullerton"], 2400), ("Armitage", ["Armitage"], 2000), ("North", ["North Ave"], 1600),
      ("Division", ["Division"], 1200), ("Chicago", ["Chicago Ave"], 800), ("Madison", ["Madison"], 0),
      ("Roosevelt", ["Roosevelt"], -1200), ("Cermak", ["Cermak"], -2200), ("31st", ["31st"], -3100),
      ("Pershing", ["Pershing"], -3900), ("47th", ["47th"], -4700), ("55th", ["55th", "Garfield"], -5500),
      ("63rd", ["63rd"], -6300), ("71st", ["71st"], -7100), ("79th", ["79th"], -7900), ("87th", ["87th"], -8700),
      ("95th", ["95th"], -9500), ("103rd", ["103rd"], -10300), ("111th", ["111th"], -11100),
      ("119th", ["119th"], -11900), ("127th", ["127th"], -12700)]
NS = [("Cumberland", ["Cumberland"], -8400), ("Harlem", ["Harlem"], -7200), ("Narragansett", ["Narragansett"], -6400),
      ("Austin", ["Austin"], -6000), ("Central", ["Central"], -5600), ("Laramie", ["Laramie"], -5200),
      ("Cicero", ["Cicero"], -4800), ("Pulaski", ["Pulaski"], -4000), ("Kedzie", ["Kedzie"], -3200),
      ("California", ["California"], -2800), ("Western", ["Western Ave"], -2400), ("Damen", ["Damen"], -2000),
      ("Ashland", ["Ashland"], -1600), ("Halsted", ["Halsted"], -800), ("State", ["State"], 0),
      ("King Dr", ["Martin", "Dr Martin"], 400), ("Cottage Grove", ["Cottage"], 800),
      ("Stony Island", ["Stony"], 1600), ("Jeffery", ["Jeffery"], 2000)]

LAT_PER_MILE, LON_PER_MILE = 0.014485, 0.01942
MADISON_LAT, STATE_LON = 41.8819, -87.6278


def parse(address):
    m = re.match(r"^(\d+)\s+([NSEW])\.?\s+(.*)$", address.strip())
    return (m.group(2), re.sub(r"\s+", " ", m.group(3))) if m else (None, None)


def lat_from_grid(n):
    if n >= 0:
        return MADISON_LAT + n / 800 * LAT_PER_MILE
    k, knots = -n, [(0, 0), (1200, 1), (2200, 2), (3100, 3), (3900, 4)]
    if k <= 3900:
        miles = next(ma + (k - a) / (b - a) * (mb - ma) for (a, ma), (b, mb) in zip(knots, knots[1:]) if a <= k <= b)
    else:
        miles = 4 + (k - 3900) / 800
    return MADISON_LAT - miles * LAT_PER_MILE


def fit(points, fallback):
    pts = np.array(points) if points else np.zeros((0, 2))
    if len(pts) >= 2 and np.ptp(pts[:, 0]) > 0.03:
        b, a = np.polyfit(pts[:, 0], pts[:, 1], 1)
        if abs(b) <= 0.03:
            return float(a), float(b)
    if len(pts):
        return float(np.median(pts[:, 1])), 0.0
    return fallback, 0.0


def derive(cameras):
    rows = cameras["s"] + cameras["r"]
    out = {"ew": [], "ns": []}
    for label, names, n in EW:
        pts = [(lon, lat) for addr, _, lat, lon, _ in rows for d, st in [parse(addr)]
               if d in ("E", "W") and any(st.startswith(x) for x in names)]
        a, b = fit(pts, lat_from_grid(n))
        out["ew"].append([label, round(a, 5), round(b, 5), n])
    for label, names, x in NS:
        pts = [(lat, lon) for addr, _, lat, lon, _ in rows for d, st in [parse(addr)]
               if d in ("N", "S") and any(st.startswith(s) for s in names)]
        a, b = fit(pts, STATE_LON + x / 800 * LON_PER_MILE)
        out["ns"].append([label, round(a, 5), round(b, 5), x])
    return out


if __name__ == "__main__":
    data = Path(__file__).resolve().parent.parent / "data"
    streets = derive(json.loads((data / "cameras.json").read_text()))
    (data / "streets.json").write_text(json.dumps(streets))
    print(f"streets.json: {len(streets['ew'])} east-west, {len(streets['ns'])} north-south")
