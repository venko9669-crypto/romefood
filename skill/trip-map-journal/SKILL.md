---
name: trip-map-journal
description: Build a phone-friendly trip website (GitHub Pages) with a live GPS map of food and sights, filters, photos, day-by-day walking routes, visited ticks and a travel journal, then keep updating it during the trip. Use when the user plans a city trip and wants a personal map/plan/journal like the Rome one.
---

# Trip map & journal

A single-page site hosted on GitHub Pages that the travellers open on their phones. All trip
content lives in one file, `trip.json`; `tools/build.py` turns it into `index.html`.
It was built for a Rome trip (Dec 2026) and refined through dozens of real requests. Replicate
the workflow below and reuse the files in this skill instead of rebuilding from scratch.

## What the finished site does

- Leaflet + OpenStreetMap map, sticky on top, full-screen button, "follow me" GPS (◎), hotel button (H).
- Places in two kinds: **food** (buffets, pizza, coffee…) and **sights** (monuments, churches, streets,
  transport, shops…), each with its own category colour; sights are diamonds, food are circles.
- Filters: All / Food / Sights, category chips, text search, "open now" (food hours), "hide visited".
- Each place: description, price or entry fee (✓ free / 💶 paid ~€X), hours, personal note (📝),
  distance in m/km + walking minutes from **the user's position** (or the hotel), Маршрут (Google Maps
  directions), Google Maps page link, in-page photo strip + full-screen gallery, "visited" checkbox.
- Day plans: tabs Day 1…N, "All days" and "📔 Journal". A day shows numbered stops with times and tips,
  the walking route (OSRM foot routing; metro/taxi legs drawn dashed), progress, next-stop highlight.
- Journal: visited places grouped by date, free-text notes per day, "copy journal as text".
- Visited state: ticks are saved in the browser (localStorage, per device); places the user reports as
  visited are baked into `trip.json → visited` so every device shows them. Backup/restore buttons.
- Installable to the home screen (manifest + icons), works in the browser on iOS and Android.

## Files in this skill

- `assets/template.html` – the whole app, with `__PLACEHOLDERS__` filled by build.py. Don't hand-edit index.html.
- `scripts/build.py` – trip.json + template → index.html + manifest.json; validates stops and categories.
- `scripts/fetch_photos.py` + `assets/workflows/photos.yml` – GitHub Action that downloads openly
  licensed photos from Wikimedia Commons into `img/` and `photos.json` (with author + licence).
- `scripts/geocode.py` + `assets/workflows/geocode.yml` – GitHub Action that looks up coordinates on
  OpenStreetMap for names listed in `tools/geo_queries.json` (for places you can't place yourself).
- `scripts/make_icons.py` – home-screen icons.
- `scripts/smoke_test.js` – headless test of the built page (jsdom + leaflet).
- `assets/trip.example.json` – the trip.json schema with a few real entries.
- `references/lessons.md` – what went wrong in Rome and the rules that came out of it. **Read it.**

## trip.json (schema by example: assets/trip.example.json)

- `title`, `short` (home-screen name), `subtitle`, `storage_key` (prefix for localStorage; **never change
  it mid-trip** or the user's ticks vanish), `city` (for photo searches), `hotel {name,address,lat,lng}`,
  `center [lat,lng]`.
- `categories`: `{key: {n: label, c: colour, k: "food"|"sight"}}`.
- `food[]`: name, cat, lat, lng, place_id (Google place id, used for the Maps link), desc, price, hours,
  open (`[[weekdays 0=Sun…], [[fromHour,toHour],…]]`, hours may pass 24 for after midnight, or null), optional dish.
- `sights[]`: name, cat, lat, lng, desc, entry, note (the user's own words), wiki (English Wikipedia
  title for the lead photo), fee `[paid 0|1, "text"]`.
- `days[]`: title, subtitle, color, date (YYYY-MM-DD), transit_legs (stop indexes reached by metro/taxi;
  index 0 is the start), stops `[{place: name or "HOTEL", time, tip}]`.
- `visited`: `{place name: "YYYY-MM-DD"}`.

## Workflow

1. **Collect**: city, dates, hotel address, pace (they may walk 25–30 km a day), fixed bookings
   (e.g. Vatican 13:30), last-day departure time, language for the page (Rome page was Bulgarian).
2. **Research places** in chat first, showing maps with the places tools, in the user's categories
   (buffets, local meat, pasta, pizza, sandwiches, cheap eats, coffee…). Prefer local, non-touristy
   places; give price levels. Then add the ones the user likes to trip.json. Ask for their own saved
   lists (My Maps KMZ export with "keep data up to date" unticked; screenshots of Google lists) and
   import only places in the city, keeping their notes in `note`.
3. **Repo**: the user creates a **public** repo with a README on the GitHub account that Claude's GitHub
   app can reach (check with list_repos; collaborators on another account were not enough). Then
   add_repo → clone → copy: `tools/template.html`, `tools/build.py`, `tools/fetch_photos.py`,
   `tools/geocode.py`, `.github/workflows/*.yml`, icons, `trip.json`. Run build.py, smoke_test.js, push.
   The user enables **Settings → Pages → main / root** (Claude cannot). URL: `https://<user>.github.io/<repo>/`.
4. **Photos**: pushing trip.json triggers the Action. Wait for it, pull, make a contact sheet
   (PIL grid of every new image with its index) and **look at it**; delete off-topic photos and set the
   entry to `[]` so the Action skips it. Shrink images to ≤900 px, JPEG q≈78.
5. **Days**: plan routes in geographic order around fixed times and opening hours (churches closing
   12–16, museum last entry, sunset ~16:40 in December for viewpoints). Mark transit legs. Rebuild.
6. **During the trip**, typical requests: move/remove stops by number ("remove day 3: 2–10"), add a place
   "anywhere today", mark visited (they paste the backup JSON → merge into `visited` with dates),
   cheap cafés near the hotel, shoe shop on the way, luggage storage, metro tickets. Keep each change
   small: edit trip.json → build → test → push, then summarise in a few lines what changed.

## Rules

- **Never** copy Google content into the site: no Google ratings/review counts, no review text, no
  photos cropped from Google screenshots. Offer the Google Maps link and the user's own ratings instead.
  Places-tool coordinates and place_ids for links are fine.
- Photos only from Wikimedia/Wikipedia with free licences; label example-dish photos as examples.
- Prices and hours you didn't verify are marked approximate (~). Check current facts (ticket prices,
  transport fares) with a search before stating them, and cite.
- Artifacts can't do this: the artifact sandbox blocks geolocation and remote map tiles. Use GitHub Pages.
- Reply in the user's language; keep replies short (they read on a phone while walking).
