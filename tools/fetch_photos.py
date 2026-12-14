"""Download up to 2 freely licensed photos per place from Wikimedia Commons.

Reads places.json, writes img/<key>-<n>.jpg and photos.json (keyed by place name)
with author and licence for attribution. Places that already have photos are skipped.
"""
import hashlib, html, json, os, re, time, urllib.parse, urllib.request

UA = "romefood-photo-fetcher/1.0 (https://github.com/venko9669-crypto/romefood)"
API = "https://commons.wikimedia.org/w/api.php"
OK_LIC = re.compile(r"^(cc0|cc[- ]by|public domain|pd)", re.I)
PER_PLACE = 3


def get(url, raw=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
                return data if raw else json.loads(data)
        except Exception as e:  # rate limits, timeouts
            time.sleep(2 + i * 3)
            last = e
    print("  failed", url[:120], last)
    return None


def api(**params):
    params.update(format="json", formatversion="2")
    return get(API + "?" + urllib.parse.urlencode(params)) or {}


def info(titles):
    """imageinfo for File: titles -> list of candidate dicts in the same order."""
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
                    "page": ii.get("descriptionurl", ""), "author": art[:80] or "Неизвестен автор",
                    "license": lic})
    return out


def candidates(pl):
    titles = []
    if pl.get("wiki"):
        s = get("https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(pl["wiki"]))
        if s and s.get("originalimage"):
            fn = urllib.parse.unquote(s["originalimage"]["source"].split("/")[-1])
            titles.append("File:" + fn)
    radius = 120 if pl["kind"] == "sight" else 40
    j = api(action="query", list="geosearch", gscoord=f'{pl["lat"]}|{pl["lng"]}',
            gsradius=radius, gslimit=15, gsnamespace=6)
    geo = [g["title"] for g in j.get("query", {}).get("geosearch", [])]
    j = api(action="query", list="search", srsearch=pl["query"] + " filetype:bitmap",
            srnamespace=6, srlimit=10)
    srch = [g["title"] for g in j.get("query", {}).get("search", [])]
    if pl["kind"] == "sight":
        order = titles + srch + geo
    else:  # restaurants: only files whose title names the place (nearby photos were off-topic)
        stop = {"roma", "rome", "pizzeria", "trattoria", "tavola", "calda", "food", "dal", "via", "gaeta", "termini", "tram"}
        words = [w.lower() for w in re.findall(r"[A-Za-zÀ-ÿ']{4,}", pl["name"]) if w.lower() not in stop]
        order = [t for t in srch if words and any(w in t.lower() for w in words)]
    dish = []
    if pl.get("dish"):  # a typical dish of the place, shown as an example
        j = api(action="query", list="search", srsearch=pl["dish"] + " filetype:bitmap", srnamespace=6, srlimit=10)
        dish = [g["title"] for g in j.get("query", {}).get("search", [])]
    seen, uniq = set(), []
    for t in (order[:2] if dish else order) + dish:
        if t not in seen:
            seen.add(t)
            uniq.append(t)
    res = info(uniq)
    print(f"  {pl['name']}: {len(uniq)} titles, {len(res)} usable; first: {uniq[:3]}")
    for r in res:
        r["dish"] = r["title"] in dish and r["title"] not in order
    return res


def main():
    places = json.load(open("places.json", encoding="utf-8"))
    os.makedirs("img", exist_ok=True)
    try:
        photos = json.load(open("photos.json", encoding="utf-8"))
    except FileNotFoundError:
        photos = {}
    for pl in places:
        if pl["name"] in photos:  # already checked; delete its entry to fetch again
            continue
        key = hashlib.md5(pl["name"].encode()).hexdigest()[:10]
        got = []
        for c in candidates(pl):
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
    missing = [n for n, v in photos.items() if not v]
    print("Без снимки:", len(missing), missing)


if __name__ == "__main__":
    main()
