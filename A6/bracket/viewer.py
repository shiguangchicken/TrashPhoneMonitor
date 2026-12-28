"""Build the offline review from both exported R2 STEP files using CadQuery 2.7."""
import json
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).parent
names = ["disk_reference", *["post_"+str(i) for i in range(4)], "pan_servo",
         "tilt_servo", "seat", "inverted_U", "P01", "clamp_back", "jaw-1", "jaw1", "phone", "USB"]


def meshes(filename):
    parts = {}
    for shape, path, loc, _ in cq.Assembly.load(str(HERE / filename)):
        name = path.split("/")[-1]
        if name in ("Mi10", "S20FE"):
            name = "phone"
        pts, triangles = shape.moved(loc).tessellate(.08, .16)
        parts[name] = [[round(x, 4) for p in pts for x in p.toTuple()],
                       [i for t in triangles for i in t]]
    assert set(parts) == set(names)
    return [parts[n] for n in names]


mi = meshes("A6-envelope.step")
s20 = meshes("A6-S20FE.step")
assert mi[:10] == s20[:10]
data = json.dumps([mi, s20[10:]], separators=(",", ":"))
template = (HERE / "review3d.in.html").read_text()
(HERE / "review3d.html").write_text(template.replace("/*MESHES*/", data))
