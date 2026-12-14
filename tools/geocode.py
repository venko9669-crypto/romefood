"""Look up coordinates on OpenStreetMap (Nominatim) for tools/geo_queries.json -> geo_results.json."""
import json, time, urllib.parse, urllib.request
UA = "romefood-geocode/1.0 (https://github.com/venko9669-crypto/romefood)"
qs = json.load(open("tools/geo_queries.json", encoding="utf-8"))
out = {}
for name, queries in qs.items():
    out[name] = None
    for q in queries:
        url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
            {"q": q, "format": "json", "limit": 3, "viewbox": "12.35,41.97,12.62,41.80", "bounded": 1})
        try:
            r = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30).read())
        except Exception as e:
            r = []
            print("err", q, e)
        time.sleep(1.2)
        if r:
            out[name] = {"q": q, "lat": float(r[0]["lat"]), "lng": float(r[0]["lon"]), "label": r[0]["display_name"][:120]}
            break
    print(name, out[name])
json.dump(out, open("geo_results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
