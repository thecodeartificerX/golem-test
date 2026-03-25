# Weather Dashboard — Golem Smoke Test Spec

## Goal

Build a weather dashboard as a single-page vanilla HTML/CSS/JS app. Uses the free Open-Meteo API (no API key). The spec is designed to exercise golem's parallel execution, deterministic validation, and Playwright-based final validation.

## Target Project

**Location:** `F:/Tools/Projects/golem-test/`
**Prerequisites:** Fresh git repo. `playwright.config.js` and `package.json` pre-created. `npm install` and `npx playwright install chromium` run before golem starts.

## Features

- **City search** — text input with search button. Geocodes via Open-Meteo Geocoding API (`https://geocoding-api.open-meteo.com/v1/search?name={query}&count=5`). Shows clickable result list.
- **Current weather** — displays temperature (C), weather condition text, humidity (%), wind speed (km/h) for the selected city. Uses Open-Meteo Forecast API (`https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code`).
- **5-day forecast** — five cards showing day name, high/low temperatures, and weather condition. Uses `&daily=temperature_2m_max,temperature_2m_min,weather_code&timezone=auto` on the same forecast endpoint.
- **Loading state** — spinner or text indicator visible during API calls.
- **Error handling** — user-visible error message for failed requests or no results found.
- **Responsive** — readable at both 1200px and 375px widths.

## DOM Contract

All tasks MUST use these exact IDs and class names. This is the shared interface that enables parallel development.

```
#search-input          — <input type="text"> for city name
#search-btn            — <button> to trigger search
#search-results        — <div> container for geocoded city result list
#current-weather       — <div> container for current conditions display
  #city-name           — <h2> showing selected city name
  #temperature         — <span> showing current temperature
  #condition           — <span> showing weather condition text
  #humidity            — <span> showing humidity percentage
  #wind-speed          — <span> showing wind speed
#forecast              — <div> container for forecast cards
  .forecast-card       — <div> one per day (5 total)
    .day-name          — <span> day of week
    .temp-high         — <span> daily high temperature
    .temp-low          — <span> daily low temperature
    .card-condition    — <span> weather condition text
#loading               — <div> loading indicator (hidden by default)
#error-message         — <div> error display (hidden by default)
```

## Weather Code Mapping

The Open-Meteo API returns numeric `weather_code` values (WMO codes). The app must map these to human-readable text. Minimum required mappings:

```
0        → "Clear sky"
1, 2, 3  → "Partly cloudy"
45, 48   → "Foggy"
51, 53, 55 → "Drizzle"
61, 63, 65 → "Rain"
71, 73, 75 → "Snow"
80, 81, 82 → "Rain showers"
95       → "Thunderstorm"
default  → "Unknown"
```

## File Structure

```
golem-test/
├── index.html              ← Task 1
├── styles.css              ← Task 2
├── app.js                  ← Task 3
├── tests/
│   └── weather.spec.js     ← Task 4 (final validation)
└── playwright.config.js    ← Pre-scaffolded (not a golem task)
```

## Tasks

### Task 1: HTML Structure

**Creates:** `index.html`

Build the page layout with all DOM contract elements. Must include:
- `<link rel="stylesheet" href="styles.css">` in `<head>`
- `<script src="app.js" defer></script>` before `</body>` (plain script tag, NOT `type="module"`)
- A search section at the top with `#search-input`, `#search-btn`, `#search-results`
- A main content area with `#current-weather` (containing `#city-name`, `#temperature`, `#condition`, `#humidity`, `#wind-speed`)
- A forecast section with `#forecast` (empty — JS populates `.forecast-card` elements)
- `#loading` element (hidden by default via inline `style="display:none"` or a class)
- `#error-message` element (hidden by default)
- Proper `<meta charset="UTF-8">` and `<meta name="viewport" content="width=device-width, initial-scale=1.0">`
- Page title: "Weather Dashboard"

**Acceptance criteria:**
- All DOM contract IDs present in the HTML
- Links to `styles.css` and `app.js` present
- Valid HTML5 structure with doctype, lang, charset, viewport meta

**Validation commands:**
```
rg -q 'id="search-input"' index.html
rg -q 'id="search-btn"' index.html
rg -q 'id="search-results"' index.html
rg -q 'id="current-weather"' index.html
rg -q 'id="city-name"' index.html
rg -q 'id="temperature"' index.html
rg -q 'id="condition"' index.html
rg -q 'id="humidity"' index.html
rg -q 'id="wind-speed"' index.html
rg -q 'id="forecast"' index.html
rg -q 'id="loading"' index.html
rg -q 'id="error-message"' index.html
rg -q 'styles.css' index.html
rg -q 'app.js' index.html
```

### Task 2: CSS Styling

**Creates:** `styles.css`

Style the dashboard with a clean, modern look:
- Dark or light theme (author's choice) with good contrast
- Search bar styled as a prominent input + button combo at the top
- Current weather section with large temperature display
- Forecast cards in a horizontal row (flex or grid), wrapping on small screens
- `#loading` styled as a centered spinner or pulsing text
- `#error-message` styled with a red/warning color
- `#search-results` styled as a dropdown list overlaying content below the search bar
- `.forecast-card` with subtle border or shadow, rounded corners
- Responsive: cards stack vertically below 600px width
- Body font: system font stack (`-apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif`)

**Acceptance criteria:**
- All DOM contract selectors have styles defined
- Layout is responsive (flex/grid with wrap or media query)
- Loading and error states have distinct visual styling
- No CSS syntax errors

**Validation commands:**
```
rg -q '#search-input' styles.css
rg -q '#search-results' styles.css
rg -q '#current-weather' styles.css
rg -q '.forecast-card' styles.css
rg -q '.temp-high' styles.css
rg -q '.temp-low' styles.css
rg -q '#loading' styles.css
rg -q '#error-message' styles.css
rg -q '@media' styles.css
```

### Task 3: JavaScript Application Logic

**Creates:** `app.js`

Implement all interactive behavior:
- **City search:** On `#search-btn` click (and Enter key in `#search-input`), call the Open-Meteo Geocoding API. Populate `#search-results` with clickable city names. Clear previous results first.
- **City selection:** Clicking a result in `#search-results` calls the Forecast API with that city's lat/lon. Clears the result list.
- **Current weather display:** Populate `#city-name`, `#temperature` (format: `"22°C"` — number followed by degree symbol and C), `#condition` (mapped from weather_code), `#humidity` (with "%" suffix), `#wind-speed` (with "km/h" suffix).
- **Forecast display:** Create 5 `.forecast-card` elements inside `#forecast`, each with `.day-name`, `.temp-high`, `.temp-low`, `.card-condition`.
- **Loading state:** Show `#loading` before API calls, hide after. Hide `#error-message` when starting a new request.
- **Error handling:** Show `#error-message` with descriptive text on fetch failure or when geocoding returns no results (the API returns `{}` with no `results` key when nothing matches — check for `!data.results` before accessing length). Hide `#loading`.
- **Weather code mapping:** Implement the mapping table from the spec.
- No external dependencies. Vanilla `fetch()` only.

**Acceptance criteria:**
- Search calls geocoding API and displays results
- Selecting a city fetches and displays current weather + forecast
- Weather codes mapped to readable text
- Loading indicator shown during API calls
- Errors displayed to user, not just console
- Enter key triggers search
- No global namespace pollution — wrap all code in an IIFE `(function() { ... })();`

**Validation commands:**
```
node --check app.js
rg -q 'geocoding-api.open-meteo.com' app.js
rg -q 'api.open-meteo.com/v1/forecast' app.js
rg -q 'weather_code' app.js
rg -q 'keydown|keypress|Enter' app.js
```

### Task 4: Playwright Tests (Post-Merge)

**Creates:** `tests/weather.spec.js`

This task runs after all groups (A, B, C) have merged. It is NOT part of any parallel group — it belongs in a separate sequential group (Group D) that executes after merge. The `tests/` directory is pre-created in the scaffold step.

Write Playwright tests that serve the app via a local HTTP server and verify it works. The `playwright.config.js` is pre-configured with `webServer` to run `npx serve . -l 3456 --no-clipboard` — tests should navigate to `http://localhost:3456`.

**Test cases:**
1. **Page loads** — navigate to `http://localhost:3456`, title is "Weather Dashboard", all contract elements exist (`#search-input`, `#search-btn`, `#search-results`, `#current-weather`, `#forecast`, `#loading`, `#error-message`)
2. **Search flow** — type "London" in `#search-input`, click `#search-btn`, verify `#search-results` has children within 5 seconds
3. **City selection** — click first result in `#search-results`, verify `#city-name` is not empty, `#temperature` contains `°C`
4. **Forecast renders** — after city selection, verify exactly 5 `.forecast-card` elements exist
5. **Error state** — search for gibberish string "xyzxyzxyz123", verify `#error-message` becomes visible
6. **Loading state** — use `page.route()` to intercept the geocoding API request and delay it by 1 second. Type a city and click search. Assert `#loading` is visible while the request is pending. Then fulfill the route and verify `#loading` is hidden after completion.

**Acceptance criteria:**
- All 6 test cases implemented
- Tests navigate to `http://localhost:3456` (local server started by Playwright config)
- Tests wait for network responses (no arbitrary sleeps except the deliberate delay in test 6)
- Tests pass when run with `npx playwright test`

**Note:** Task 4's deterministic validation is syntax-only. Functional correctness is gated by the Final Validation step (`npx playwright test`) which runs after this task completes.

**Validation commands:**
```
node --check tests/weather.spec.js
```

## Parallel Execution Strategy

All three creation tasks (HTML, CSS, JS) touch separate files and reference only the DOM contract defined in this spec. They can run in parallel.

**Group A:** Task 1 (HTML)
**Group B:** Task 2 (CSS)
**Group C:** Task 3 (JS)

All three groups run concurrently. No intra-group dependencies needed — each task creates a single file using only the DOM contract above.

**Group D (after merge):** Task 4 (Playwright tests)
- Runs after Groups A, B, C have merged into the target branch.
- The full Playwright suite is the integration gate.

## Final Validation

After all groups merge, run:

```
npx playwright test --reporter=list
```

All 6 tests must pass.

**Note:** Tests 2-6 hit the live Open-Meteo API over the network. Internet access is required. If the API is unreachable, those tests will fail with network errors.

## Pre-Scaffold (Before Golem Runs)

The following must exist in the repo before running `golem run`:

**`package.json`:**
```json
{
  "name": "golem-test",
  "private": true,
  "devDependencies": {
    "@playwright/test": "^1.58.0",
    "serve": "^14.0.0"
  }
}
```

**`playwright.config.js`:**
```js
const { defineConfig } = require('@playwright/test');

module.exports = defineConfig({
  testDir: './tests',
  timeout: 30000,
  use: {
    headless: true,
    baseURL: 'http://localhost:3456',
  },
  webServer: {
    command: 'npx serve . -l 3456 --no-clipboard',
    port: 3456,
    reuseExistingServer: true,
  },
});
```

**Setup commands (run once before golem):**
```bash
mkdir tests
npm install
npx playwright install chromium
```

## API Reference

**Geocoding:** `GET https://geocoding-api.open-meteo.com/v1/search?name={city}&count=5`
Returns `{ results: [{ name, country, latitude, longitude }] }` when matches exist. Returns `{}` (no `results` key) when no cities match — treat missing or empty `results` as a no-results error.

**Forecast:** `GET https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code&daily=temperature_2m_max,temperature_2m_min,weather_code&timezone=auto`
Returns `{ current: { temperature_2m, relative_humidity_2m, wind_speed_10m, weather_code }, daily: { time[], temperature_2m_max[], temperature_2m_min[], weather_code[] } }`
