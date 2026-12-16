# Lessons from the Rome build

## Hosting and access
- Claude artifact pages: no geolocation, no remote images (map tiles) → useless for a GPS map. A first
  artifact version was a dot diagram; the user wanted a real map, so we moved to GitHub Pages.
- Google My Maps (KML import) is a quick no-hosting fallback with real GPS and layers.
- Claude could not create repos, enable Pages, or push to a repo whose owner had not installed the
  Claude GitHub app. Adding the bot account as collaborator did not help. What worked: the user created a
  public repo on the account Claude's GitHub connection uses; add_repo then succeeded.
- The Claude workspace cannot reach Wikimedia/OSM/Google; GitHub Actions can. Use Actions for downloads
  and geocoding, poll the run with `gh api repos/<o>/<r>/actions/runs`, then `git pull`.

## Photos
- Geosearch around a restaurant returns street/bus photos; restaurants almost never have free photos.
  Only accept restaurant files whose title contains the place name; otherwise use an example dish photo
  labelled as such, or nothing.
- Sights: Wikipedia lead image + Commons search + geosearch works, but about 1 in 4 results is off-topic
  (other churches, paintings in museums, a Ferrari, "cornetto" the instrument). Always review a contact sheet.
- Generic searches ("pizza", "panino") sometimes return nothing on one run and fine results on the
  next; a retry usually fixes it.
- Users asked for "photos from Google" and to "crop the screenshots" — decline both (copyright), explain
  in one line, and deliver free photos instead.

## Data and UX
- Keep every edit in trip.json; days refer to places by exact name (build.py checks this).
- localStorage is per browser: the home-screen app on iPhone has separate storage from Safari. Baking the
  visited list into trip.json makes it shared across devices.
- Default distances from the user's live position (GPS auto-starts if permission was granted earlier),
  with a toggle to measure from the hotel; show "350 м · ~5 мин" / "1.8 км · ~29 мин".
- Route cache key is a hash of days+hotel, so changing a day redraws its route automatically.
- Users move fast (15 km in 4 h). Plan generously, then let them prune by stop number.
- Morning metro with luggage is a no-go; put shopping/errands after checkout and near the station, and
  suggest left-luggage (station desk ~€6/5 h; apps €4–6/day).
- Wednesday papal audience: St Peter's Basilica opens in the afternoon. Churches often close 12–16.

## Testing
- jsdom has no SVG renderer for Leaflet polylines: stub `SVGSVGElement.prototype.createSVGRect`.
- Re-query buttons after each click; the tab bar is re-rendered.
