# Golem Test Case — Weather Dashboard

## What This Is
A weather dashboard smoke test for [golem-cli](https://github.com/sak1b/golem-cli). Vanilla HTML/CSS/JS app using the Open-Meteo API (no API key needed). Designed to exercise golem's parallel execution, deterministic validation, and Playwright-based integration testing.

## Quick Start
```bash
npm install                       # Install dev dependencies
npx playwright install chromium   # Install browser for tests
npx playwright test               # Run integration tests
npx serve . -l 3456               # Serve locally for manual testing
```

## Project Structure
```
index.html              ← Page layout (DOM contract)
styles.css              ← Styling
app.js                  ← Application logic (API calls, DOM manipulation)
tests/
  weather.spec.js       ← Playwright integration tests
playwright.config.js    ← Playwright config (serves on localhost:3456)
docs/
  spec.md               ← Golem spec file
```

## DOM Contract
All elements use fixed IDs/classes defined in `docs/spec.md`. Do not rename or restructure DOM IDs without updating all three files (HTML, CSS, JS) and the Playwright tests.

## APIs Used
- **Open-Meteo Geocoding:** `https://geocoding-api.open-meteo.com/v1/search` — no API key
- **Open-Meteo Forecast:** `https://api.open-meteo.com/v1/forecast` — no API key
- Internet access required for both the app and Playwright tests

## Coding Conventions
- Vanilla JS only — no frameworks, no build tools
- IIFE pattern in `app.js` — no global namespace pollution
- System font stack in CSS
- All validation uses `rg` (ripgrep), not `grep`

## Testing
- **Framework:** Playwright with Chromium (headless)
- **Run:** `npx playwright test --reporter=list`
- **Server:** Auto-started by Playwright config on `localhost:3456`
- Tests hit live Open-Meteo API — requires internet
