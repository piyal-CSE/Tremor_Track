# Tremor Track 3.10 — official impact assessment

A map-first earthquake explorer using verified USGS data, with optional persistent regional alert inbox, official impact products. Not a prediction or emergency warning service.

## Interface update

The interface adopts the Heebo typography, forest-green navigation, gradient hero, pale background and rounded panels from AgriLens v2.0. Country search filters the currently retrieved catalogue by bundled Natural Earth land polygons (offshore events excluded) and updates the map, statistics and events. Search does not retrieve additional events by itself; use the historical catalogue when needed.

## Impact assessment

Select any earthquake on the map or recent-event list, choose Impact Assessment, and retrieve the report. FastAPI fetches the selected USGS event detail, returning available preferred ShakeMap and PAGER products. The visual report includes MMI/CDI, official PAGER category, tsunami flag, a zoomable publisher-supplied ShakeMap image, estimated loss histograms and exposure map. Download a text summary, export the source links and report as JSON, print to PDF, or open the official onePAGER PDF if available. The image viewer is not a geographic raster overlay. No independent loss prediction is performed.

Both frontend and backend must be running. Report components may be unavailable for smaller or recent events; missing values are not interpreted as zero. The browser loads official images directly from USGS. See [impact notes](docs/IMPACT.md).

## Quick start (free frontend)

Node.js 22 recommended. From this folder:

```sh
npm ci
npm test
npm run build
npm run dev
```

Open http://localhost:5173. No database or credentials required. The production build includes an offline application shell; previously retrieved earthquake snapshots may be available from local storage. Map tiles and uncached observations need a network connection. The offline shell is not an offline warning system.

## Optional backend (Windows PowerShell)

Use a second terminal at the repository root. Python 3.11 or 3.12 recommended.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --port 8000
```

On macOS/Linux: `python3 -m venv .venv`, `source .venv/bin/activate`, install requirements, then start uvicorn as above. Vite automatically proxies `/api` to port 8000. No manual token or URL entry is required. Swagger UI: http://localhost:8000/docs. SQLite stores observed events, browser-specific subscriptions and deduplicated alert records. The server polls the past-hour feed every 60 seconds. The persistent inbox does not send email, SMS or background push. Outages longer than the feed window may miss events.

## No accounts or login

All visitors can use monitoring, analytics, and impact without signing in. Persistent regional alerts use a random 256-bit secret created automatically in browser localStorage. The server stores only a hash-derived owner ID. Use the same browser and origin to access subscriptions; clearing site data or switching devices loses access. Use HTTPS in production. Older account-owned and ownerless subscriptions remain in the database but are not visible or polled in this release; back up the database and recreate desired subscriptions in the new interface. No account routes or email delivery are exposed.

Database-backed limits apply per browser and per IP.

## Optional PostgreSQL/PostGIS and Docker

SQLite is sufficient for local and small single-server deployments. No separate database service is needed. Frontend-only use needs no database; the backend uses SQLite for persistent alerts, stored events and rate limits. Keep your existing SQLite file and browser origin to preserve subscriptions.

Copy `.env.example` to `.env`, replace the database password with a strong random URL-safe value (no punctuation that breaks database URLs), and run `docker compose up --build`. Do not run the SQLite API simultaneously. The database is not exposed publicly. PostGIS provides indexed geographic queries through GET /events. The API binds to localhost. For remote use configure HTTPS, a reverse proxy, restrictive CORS, authentication, rate limits, backups and monitoring before exposing it. Keep one polling worker. `VITE_API_URL` must be set at frontend build time; it is public, never a secret.

## GIS & analytics

- Live and custom historical USGS queries with UTC dates (end exclusive), magnitude, place substring and radius filters.
- Map-click center, bundled atlas and optional street/satellite tiles, screen-space clustering and relative density, depth colors, plate boundaries and map playback.
- CSV and GeoJSON exports; magnitude and depth distributions and time charts. The historical query cap is 20,000; narrow filters rather than silently truncating. Changing historical search constraints requires a new request.
- Plate boundaries: Peter Bird (2003), doi:10.1029/2001GC000252, via https://github.com/fraxen/tectonicplates (ODC Attribution 1.0). Tile providers retain their attribution and usage policies. The density overlay is count-based and zoom-dependent, not a hazard or intensity map. Place search filters catalogue descriptions, not a geocoding service.

## Offline research

Experimental forecasting is available only in offline research scripts. Install `requirements-research.txt` to run them. `/impact` returns available official USGS ShakeMap/PAGER metadata and product links, not a proprietary exposure estimate.

Run a reproducible chronological regional count experiment (actual USGS download required):

```sh
python -m research.evaluate --start 2020-01-01 --end 2021-01-01 --lat 38 --lon 142 --radius 300 --min-mag 3 --output research-results.json
```

Training mean, rolling seven-day mean and Poisson regression are evaluated with chronological 70/30 split, rolling observed lag features, count likelihood, MAE and Brier score. See `docs/RESEARCH.md`. No empirical research results are supplied.

## Deployment and verification

Frontend GitHub Pages workflow builds/tests and deploys `dist` from main. In GitHub Settings > Pages choose GitHub Actions. Backend CI runs Python tests. GitHub Pages hosts only frontend; backend requires a separate host and HTTPS for a remote deployment. For GitHub Pages, deploy the API separately, set the repository Actions variable `VITE_API_URL` to its HTTPS base URL (e.g. `https://api.example.com/api`), and set backend `CORS_ORIGINS` to the frontend origin (e.g. `https://piyal-cse.github.io`). Visitors never enter this URL. For a single-host deployment, run `npm run build`, set `SERVE_FRONTEND=1`, and start uvicorn; the backend serves `dist` and `/api` on the same origin. Use HTTPS in production. Preserve your working v2 branch and merge after checking the new version locally.

`pip install -r requirements-dev.txt
python -m pytest -q` runs backend tests. `npm test` and `npm run build` verify the frontend. The development release has not been browser-tested or tested with live external services in its creation environment. See `docs/VERIFICATION.md` for exact checks and limitations.

## v3.1: key-free map and redesigned workspace

The default Seismic atlas is bundled with the application and needs no tile API key. Optional Street and Satellite layers require network access and fall back to the atlas on tile load failure. The v3.9 navigation separates Live Monitor, Earthquake Explorer, Analytics, Impact Assessment and Alerts. Backend availability is reported directly on connected-service pages. No login is required; select an event on the map for impact assessment. Offline research scripts remain in research/. See [map and UI notes](docs/MAP-AND-UI.md) for attribution, limitations and upgrade instructions.

## Verification and caveats

Ten backend tests passed using SQLite and mocked external data. Frontend type checking, build and browser testing, PostgreSQL, HTTPS still require verification. No account authentication or email workflows remain. Before public deployment, review anonymous data retention, privacy, rate limiting and cost controls.

## v3.8 hardening and production deployment
See [deployment](docs/DEPLOYMENT.md) and [security review](docs/SECURITY.md). The single-host Docker build serves both the UI and backend on one origin. The Docker production compose adds Caddy HTTPS and a persistent SQLite volume.
