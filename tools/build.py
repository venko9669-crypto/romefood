"""Build index.html and manifest.json from trip.json + tools/template.html.

Usage:  python tools/build.py            (run from the repo root)
"""
import hashlib, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
trip = json.loads((ROOT / "trip.json").read_text(encoding="utf-8"))
tpl = (ROOT / "tools" / "template.html").read_text(encoding="utf-8")
J = lambda v: json.dumps(v, ensure_ascii=False)

food = [[f["name"], f["cat"], f["lat"], f["lng"], f.get("place_id", ""), f.get("desc", ""),
         f.get("price", ""), f.get("hours", ""), f.get("open")] for f in trip.get("food", [])]
sights = [[s["name"], s["cat"], s["lat"], s["lng"], s.get("desc", ""), s.get("entry", ""),
           s.get("note", ""), s.get("wiki", ""), s.get("fee") or [0, "Безплатно"]] for s in trip.get("sights", [])]
days = [[d["title"], d.get("subtitle", ""), d.get("color", "#a8322a"),
         [[s["place"], s.get("time", ""), s.get("tip", "")] for s in d["stops"]], d.get("date", "")]
        for d in trip.get("days", [])]
transit = {str(i): d.get("transit_legs", []) for i, d in enumerate(trip.get("days", []))}

names = {x[0] for x in food} | {x[0] for x in sights}
missing = [s[0] for d in days for s in d[3] if s[0] != "HOTEL" and s[0] not in names]
if missing:
    raise SystemExit(f"Stops not found among places: {missing}")
for x in food + sights:
    if x[1] not in trip["categories"]:
        raise SystemExit(f"Unknown category {x[1]!r} for {x[0]}")

h = trip["hotel"]
routev = hashlib.md5(J([days, transit, h["lat"], h["lng"]]).encode()).hexdigest()[:8]
out = (tpl.replace("__TITLE__", trip["title"]).replace("__SHORT__", trip.get("short", trip["title"]))
       .replace("__SUBTITLE__", trip.get("subtitle", "")).replace("__KEY__", trip["storage_key"])
       .replace("__HOTEL_LL__", J([h["lat"], h["lng"]])).replace("__HOTEL_NAME__", J(h["name"]))
       .replace("__HOTEL_ADDR__", J(h.get("address", ""))).replace("__CENTER__", J(trip["center"]))
       .replace("__CATS__", J(trip["categories"])).replace("__TRANSIT__", J(transit))
       .replace("__VBASE__", J(trip.get("visited", {}))).replace("__ROUTEV__", routev)
       .replace("__FOOD__", J(food)).replace("__SIGHTS__", J(sights)).replace("__DAYS__", J(days)))
left = [k for k in ("__TITLE__", "__FOOD__", "__SIGHTS__", "__DAYS__", "__KEY__") if k in out]
if left:
    raise SystemExit(f"Unfilled placeholders: {left}")
(ROOT / "index.html").write_text(out, encoding="utf-8")
(ROOT / "manifest.json").write_text(J({
    "name": trip["title"], "short_name": trip.get("short", trip["title"]), "start_url": "./", "scope": "./",
    "display": "standalone", "background_color": "#ffffff", "theme_color": "#a8322a",
    "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
              {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]}), encoding="utf-8")
print(f"Built: {len(food)} food, {len(sights)} sights, {len(days)} days, {len(trip.get('visited', {}))} visited")
