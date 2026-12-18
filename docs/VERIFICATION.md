# Verification report

Executed in the creation environment:
- Python backend/research tests: 9 passed (SQLite persistence, browser ownership isolation, retired login endpoint, removed assistant routes, public access, shared rate limiting, deduplication and model tests).
- Python bytecode compilation: passed.
- TypeScript syntax-only transpilation using globally installed TypeScript: zero syntax diagnostics. This is not a type check.
- Service worker generator syntax: checked.

Not executed: npm install, frontend unit tests, full TypeScript type checking, Vite production build, browser/visual tests, real USGS/tile/plate downloads, PostGIS Docker integration, real catalogue research experiment. The environment cannot resolve npm registry hosts. Run the README checks locally before merging. No GitHub writes or deployment performed.

Scope limitations: this is a development integration, not a production-certified release. No PNG map export, full geocoding, true kernel-density raster, server push/email/SMS, multi-tenant accounts, independent population exposure model, deep-learning/ETAS benchmark, completed publication. The density overlay is a screen-space count visualization. The experimental count forecast is optional and should not be used for emergency decisions.

## v3.7 update
Removed Settings navigation and rendering. Automatic backend checks and alert controls remain on their existing service pages. Re-ran backend tests (9 passed) and syntax-only transpilation of both changed TSX files (0 diagnostics). No full frontend build or browser test performed for this update.

## v3.8
10 backend tests passed on SQLite with mocked upstream responses, including new security regression tests. npm audit attempted but DNS failed. Frontend production build, browser responsive verification, container build, live HTTPS and Python dependency audit were not run successfully in this environment. The user's earlier v3.7 build/tests were successful, not evidence of a v3.8 build.
