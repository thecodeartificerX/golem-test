# Google Maps Business Scraper

## What This Is
A Python CLI that searches Google Places API for businesses by type and area, then displays the top 10 results in a formatted terminal table.

## Quick Start
```bash
uv sync
uv run python main.py --type "coffee shops" --area "Brooklyn, NY"
```

## Prerequisites
- **Python 3.12+**
- **uv** — package manager
- **Google Maps API key** — set in `.env` as `GOOGLE_MAPS_API_KEY`

## Coding Conventions
- **Package manager:** uv (never pip)
- **Strict typing** — explicit types everywhere, no `Any`
- **Always use `encoding="utf-8"`** on file I/O (Windows compat)
- **Formatter/Linter:** ruff

## Project Structure
```
main.py           # CLI entry point (argparse)
places.py         # Google Places API client
pyproject.toml    # Project config + dependencies
.env.example      # API key placeholder
.gitignore
```

## Dependencies
- **httpx** — HTTP client for API calls
- **rich** — Terminal table display
- **python-dotenv** — Load .env file
