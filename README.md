# Rome — travel map & journal

Live: https://venko9669-crypto.github.io/romefood/

Everything about the trip lives in **trip.json** (places, days, hotel, visited, categories).
Edit it, then run `python tools/build.py` to regenerate `index.html` and `manifest.json`.

- `tools/template.html` – the app (Leaflet map, filters, day routes, GPS, journal)
- `tools/fetch_photos.py` + `.github/workflows/photos.yml` – free photos from Wikimedia Commons into `img/` + `photos.json`
- `tools/geocode.py` + `.github/workflows/geocode.yml` – coordinates from OpenStreetMap

## Reusable skill

`skill/trip-map-journal/` holds the workflow, template and scripts to build a site like this for another trip (`skill/trip-map-journal.skill` is the same folder zipped).
