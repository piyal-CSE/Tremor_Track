# 3.1 — Seismic operations interface

## Key-free geography
The default atlas uses bundled Natural Earth 1:110m country polygons, a public-domain dataset (https://www.naturalearthdata.com/about/terms-of-use/). The source was the Natural Earth low-resolution country shapefile distributed as a pyogrio test fixture. Coordinates were simplified and rounded to three decimal places. This is generalized geographic reference data, not a navigation map or authoritative boundary determination. The atlas does not request any map tiles, token, account or API key. It can render without internet after the application has loaded. Earthquake updates, the optional tectonic overlay and online basemaps still require network access.

Street uses OpenStreetMap standard tiles (https://tile.openstreetmap.org/{z}/{x}/{y}.png); Satellite uses Esri World Imagery. These are optional online services, with provider attribution and applicable usage terms. If an image tile fails to load, the app switches back to the bundled atlas with a visible message. Some providers may return error text embedded in a valid image, which cannot be reliably detected by the tile-error event; select Seismic atlas manually in that case. No tile prefetching or offline tile cache was added.

## Workspaces
- Monitor: event filters, key-free map, replay controls, event feed and selected event information.
- Analytics: same event filters and historical catalogue query, activity and distributions.
- v3.7: six dedicated workspaces; no AI assistant, login or Settings page. Backend connectivity remains automatic. Select an event on the map before opening event-dependent pages.

## Upgrade
Use a fresh extracted folder or replace the listed changed files in your existing branch, keeping any private .env settings. No dependency changes are required relative to 3.0. Run npm install, npm test, npm run build and npm run dev. If using an older deployed PWA, close previous tabs and reload; if necessary unregister the previous service worker in DevTools > Application > Service Workers and clear site cache. This may remove previously cached data.

## Verification
Backend tests: 7 passed. Frontend TypeScript syntax-only transpilation: no diagnostics. Full dependency type check, npm tests, production build, live tile requests and visual/browser validation could not be run here because dependencies and npm network access are unavailable. No claim is made that a specific provider returned the user-reported API-key image; CARTO was the previous default and has been removed. Existing research and backend limitations remain unchanged.

## 3.2 verification
All seven backend tests passed; TypeScript transpilation reported zero syntax diagnostics. Full npm build and browser checks remain unverified. The Explorer and Monitor share the existing catalogue and map state; connected-service responses are currently displayed as structured JSON. The access token remains in memory across pages and is cleared on reload.
