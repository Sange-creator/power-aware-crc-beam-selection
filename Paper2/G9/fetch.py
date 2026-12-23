"""Buildings and roads from OpenStreetMap for every tile in tiles.csv. python3 fetch.py"""
import csv
import hashlib
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

H = Path(__file__).resolve().parent
OUT = H.parents[1] / "Sim/osm/g9"
OUT.mkdir(exist_ok=True)
LOCKED = ("pokhara", "bharatpur", "butwal", "barcelona", "hong", "lima", "seattle", "oklahoma", "boston")
for r in csv.DictReader(open(H / "tiles.csv")):
    assert not any(x in r["city"] for x in LOCKED)
    f = OUT / f"{r['city']}.json"
    if f.exists():
        continue
    la, lo, d = float(r["lat"]), float(r["lon"]), .0065
    b = f"({la - d},{lo - d * 1.3},{la + d},{lo + d * 1.3})"
    q = f'[out:json][timeout:60];(way[building]{b};relation[building]{b};way[highway]{b};);out body;>;out skel qt;'
    for k in range(6):
        try:
            x = urllib.request.urlopen(urllib.request.Request("https://overpass-api.de/api/interpreter", data=urllib.parse.urlencode({"data": q}).encode(), headers={"User-Agent": "osm-buildings-script/1.0"}), timeout=80).read()
            j = json.loads(x)
            assert "remark" not in j and j["elements"], j.get("remark", "empty")
            f.write_bytes(x)
            print(r["city"], r["use"], len(x), "bytes", j["osm3s"]["timestamp_osm_base"], hashlib.sha256(x).hexdigest()[:16], flush=True)
            break
        except Exception as e:
            print("  retry", r["city"], repr(e)[:90], flush=True)
            time.sleep(15 * (k + 1))
    time.sleep(6)
