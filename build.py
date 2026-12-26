"""Build index.html by inlining the camera, boundary and street data into the template."""
import json
from datetime import date
from pathlib import Path

root = Path(__file__).parent
load = lambda name: json.loads((root / "data" / name).read_text())
cams, boundary, streets, meta = load("cameras.json"), load("boundary.json"), load("streets.json"), load("meta.json")

updated = date.fromisoformat(meta["updated"])
compact = lambda o: json.dumps(o, separators=(",", ":"))
html = (root / "src/index.template.html").read_text()
html = (html.replace("__CAMS__", compact(cams))
            .replace("__BOUNDARY__", compact(boundary))
            .replace("__STREETS__", compact(streets))
            .replace("__UPDATED__", f"{updated:%B} {updated.day}, {updated.year}"))
(root / "index.html").write_text(html)
print(f"index.html: {len(html):,} bytes, {len(cams['s'])} speed + {len(cams['r'])} red-light cameras")
