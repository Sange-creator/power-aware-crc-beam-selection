"""Buildings from OpenStreetMap ((c) OpenStreetMap contributors, ODbL) around a point. python3 fetch_osm.py <lat> <lon> <out.json>"""
import json
import sys
import time
import urllib.parse
import urllib.request

lat, lon, r = float(sys.argv[1]), float(sys.argv[2]), .0065
box = f"({lat - r},{lon - r * 1.3},{lat + r},{lon + r * 1.3})"
q = f"[out:json][timeout:50];(way[building]{box};relation[building]{box};);out body;>;out skel qt;"
for k in range(5):
    u = ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter")[k % 2]
    try:
        x = urllib.request.urlopen(urllib.request.Request(u, data=urllib.parse.urlencode({"data": q}).encode(), headers={"User-Agent": "osm-buildings-script/1.0"}), timeout=40).read()
        j = json.loads(x)
        w = [e for e in j["elements"] if e.get("tags", {}).get("building")]
        assert w, "no buildings"
        open(sys.argv[3], "wb").write(x)
        print(len(x), "bytes,", len(w), "buildings, height tag:", sum("height" in e["tags"] for e in w), j["osm3s"]["timestamp_osm_base"])
        break
    except Exception as e:
        print(u.split("/")[2], repr(e)[:120], flush=True)
        time.sleep(8)
