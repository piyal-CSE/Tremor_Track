# AgriLens interface update (3.9)
- Based on the supplied Tremor Track 3.9 project and country-search patch, using the supplied AgriLens AI 2.0 design as reference.
- Heebo font (Google Fonts, system fallback); matching green sidebar, hero, cards, responsive navigation, form controls, map palette and PWA colors.
- No new application features, accounts, AI services, or settings were added. Backend and database code are unchanged.
- Country search uses the bundled generalized land polygons. Offshore events are excluded and the search only filters retrieved events. Clearing the selection returns to the world map.
- The package lock uses Vitest 5.1.2 and Zod 4.6.7 to match the previously reported local security upgrade.
- Verification: 11 frontend tests passed, TypeScript and production build passed (existing large chunk and Zod comment warnings). npm audit reported zero vulnerabilities at the time of this check. Desktop and 390px mobile smoke tests used intercepted representative USGS data, not live data; actual tiles, network availability, notifications and optional backend were not revalidated.
