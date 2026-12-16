"""Download up to 2-3 freely licensed photos per place from Wikimedia Commons.

Reads trip.json (food + sights), writes img/<key>-<n>.jpg and photos.json keyed by place name,
with author and licence for the caption. A place already in photos.json is skipped (delete its
entry to fetch again). Runs inside GitHub Actions (the Claude workspace cannot reach Wikimedia).

Per-place optional fields in trip.json:
  wiki         English Wikipedia title, its lead image is tried first (sights)
  photo_query  Commons search text (default: name + city)
  dish         example-dish search, shown with the caption "Примерно ястие" (restaurants)
"""
import hashlib, html, json, os, re, time, urllib.parse, urllib.request

UA = "trip-map-photo-fetcher/1.0 (personal travel page)"
API = "https://commons.wikimedia.org/w/api.php"
OK_LIC = re.compile(r"^(cc0|cc[- ]by|public domain|pd)", re.I)
PER_PLACE = 3
STOP = {"roma", "rome", "pizzeria", "trattoria", "tavola", "calda", "food", "dal", "via", "bar", "caffe", "caffè", "ristorante"}


def get(url, raw=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    last = None
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
                return data if raw else json.loads(data)
        except Exception as e:
            last = e
            time.sleep(2 + i * 3)
    print("  failed", url[:120], last)
    return None


def api(**params):
    params.update(format="json", formatversion="2")
    return get(API + "?" + urllib.parse.urlencode(params)) or {}


def info(titles):
    if not titles:
        return []
    j = api(action="query", titles="|".join(titles[:40]), prop="imageinfo",
            iiprop="url|mime|size|extmetadata", iiurlwidth="900")
    pages = {p["title"]: p for p in j.get("query", {}).get("pages", [])}
    norm = {n["from"]: n["to"] for n in j.get("query", {}).get("normalized", [])}
    out = []
    for t in titles:
        p = pages.get(norm.get(t, t))
        if not p or "imageinfo" not in p:
            continue
        ii = p["imageinfo"][0]
        md = ii.get("extmetadata", {})
        lic = html.unescape(re.sub("<[^>]+>", "", md.get("LicenseShortName", {}).get("value", "")))
        art = html.unescape(re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", ""))).strip()
        if ii.get("mime") not in ("image/jpeg", "image/png", "image/webp"):
            continue
        if ii.get("width", 0) < 640 or not OK_LIC.match(lic):
            continue
        out.append({"title": p["title"], "thumb": ii.get("thumburl") or ii["url"],
                    "page": ii.get("descriptionurl", ""), "author": art[:80] or "Unknown", "license": lic})
    return out


def search(q, n=10):
    j = api(action="query", list="search", srsearch=q + " filetype:bitmap", srnamespace=6, srlimit=n)
    return [g["title"] for g in j.get("query", {}).get("search", [])]


def candidates(pl, city):
    query = pl.get("photo_query") or f'{pl["name"]} {city}'
    srch = search(query)
    if pl["kind"] == "sight":
        lead = []
        if pl.get("wiki"):
            s = get("https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(pl["wiki"]))
            if s and s.get("originalimage"):
                lead.append("File:" + urllib.parse.unquote(s["originalimage"]["source"].split("/")[-1]))
        j = api(action="query", list="geosearch", gscoord=f'{pl["lat"]}|{pl["lng"]}', gsradius=120, gslimit=15, gsnamespace=6)
        geo = [g["title"] for g in j.get("query", {}).get("geosearch", [])]
        order, dish = lead + srch + geo, []
    else:  # restaurants: only files that name the place; nearby photos are usually off-topic
        words = [w.lower() for w in re.findall(r"[A-Za-zÀ-ÿ']{4,}", pl["name"]) if w.lower() not in STOP]
        order = [t for t in srch if words and any(w in t.lower() for w in words)][:2]
        dish = search(pl["dish"]) if pl.get("dish") else []
    seen, uniq = set(), []
    for t in order + dish:
        if t not in seen:
            seen.add(t)
            uniq.append(t)
    res = info(uniq)
    for r in res:
        r["dish"] = r["title"] in dish and r["title"] not in order
    return res


def main():
    trip = json.load(open("trip.json", encoding="utf-8"))
    cats, city = trip["categories"], trip.get("city", "")
    places = [dict(p, kind=cats[p["cat"]]["k"]) for p in trip.get("food", []) + trip.get("sights", [])]
    os.makedirs("img", exist_ok=True)
    try:
        photos = json.load(open("photos.json", encoding="utf-8"))
    except FileNotFoundError:
        photos = {}
    for pl in places:
        if pl["name"] in photos:
            continue
        key = hashlib.md5(pl["name"].encode()).hexdigest()[:10]
        got = []
        for c in candidates(pl, city):
            if len(got) >= PER_PLACE:
                break
            data = get(c["thumb"], raw=True)
            if not data or len(data) < 15000:
                continue
            fn = f"img/{key}-{len(got) + 1}.jpg"
            open(fn, "wb").write(data)
            got.append({"f": fn, "a": c["author"], "l": c["license"], "s": c["page"], **({"d": 1} if c.get("dish") else {})})
            time.sleep(0.5)
        photos[pl["name"]] = got
        print(f'{len(got)} photo(s): {pl["name"]}')
        time.sleep(0.5)
    json.dump(photos, open("photos.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("No photos:", [n for n, v in photos.items() if not v])


if __name__ == "__main__":
    main()
