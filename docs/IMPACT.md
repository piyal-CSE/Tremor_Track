# Official impact report

## Data and provenance
- FastAPI POST /api/impact accepts an event identifier only, then calls the official USGS event detail endpoint. Existing public rate limits apply.
- The response preserves reported MMI/CDI, PAGER alert, tsunami flag and allowed product links; it adds the retrieval timestamp and source update metadata.
- Preferred products are selected by USGS preferredWeight, then product updateTime, excluding DELETE records. Missing fields remain null.
- The server allowlists known product file names, including the root-level onepager.pdf, alerts and exposure graphics (and historical download/ paths); only HTTPS earthquake.usgs.gov URLs are retained. The frontend also checks source URLs.
- No additional server-side fetch of product URLs, no AI, no estimate calculation, no independent warning system.
- Population exposure is presented as the official exposure map and linked PDF/JSON data, not a locally reconstructed exposure table. The ShakeMap image is zoomable and scrollable, not a georeferenced raster layer. If assets fail to load, an explicit fallback link is shown.
- Official PAGER graphics and onePAGER may not be available for a selected event. Loss estimates are modeled, not confirmed. A zero tsunami flag is not an all-clear.
- Product guide: https://ghsc.code-pages.usgs.gov/hazdev/pdl/userguide/products/known-types/losspager.html
- USGS PAGER: https://earthquake.usgs.gov/data/pager/onepager.php
- Intensity reference: https://www.usgs.gov/programs/earthquake-hazards/modified-mercalli-intensity-scale
- Print via the browser PDF dialog; download official PDF separately when published. The text/JSON exports contain values, source links and limitations, not embedded images.

## Run
Start Uvicorn on port 8000 and Vite on port 5173 in separate terminals. No backend token is needed for the impact report. Other backend functionality remains unchanged.

## Verification
- 14 frontend tests and 13 Python tests passed; production build succeeded with pre-existing Zod comment and large-chunk warnings.
- npm audit reported zero vulnerabilities at verification time.
- Desktop and 390px mobile Chromium smoke tests used intercepted fixture event details and fixture images: successful report, map zoom, summary download, official PDF link, absent products, 502 handling, and no JS errors or mobile overflow. No fixture data is bundled into the runtime. Actual USGS reachability/asset availability and browser print output were not live-verified.
