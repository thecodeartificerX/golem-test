# Google Maps Business Scraper

## Overview

Build a Python CLI tool that searches Google Places API for businesses by type and area, then displays the top 10 results in a rich terminal table.

**Usage:**
```bash
uv run python main.py --type "coffee shops" --area "Brooklyn, NY"
```

**Output:** A rich table with columns: #, Name, Rating, Reviews, Address, Price Level

## Tasks

### Task 1: Project scaffold + Google Places API client

**1.1** Create `pyproject.toml`:
```toml
[project]
name = "biz-scraper"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
    "httpx>=0.28",
    "rich>=14",
    "python-dotenv>=1.0",
]

[tool.ruff]
line-length = 120
```

**1.2** Create `.env.example`:
```
GOOGLE_MAPS_API_KEY=your-api-key-here
```

**1.3** Create `places.py` — Google Places API client:

**Research step:** Before implementing, dispatch a sub-agent to use **WebSearch** and **WebFetch** to look up the latest 2026 Google Places API (New) documentation — verify the current Text Search endpoint URL, request/response format, field masks, and how ratings/price levels are returned. Do NOT rely on training data for the API surface.

- `BusinessResult` dataclass: `name` (str), `rating` (float), `review_count` (int), `address` (str), `price_level` (str)
- `search_businesses(api_key: str, business_type: str, area: str, limit: int = 10) -> list[BusinessResult]`
  - Calls Google Places Text Search (New) API
  - Query = `f"{business_type} in {area}"`
  - Returns up to `limit` results parsed into `BusinessResult` objects
  - Handles missing fields gracefully (default rating=0.0, price_level="N/A", etc.)
  - Uses `httpx` for HTTP requests
  - All file I/O uses `encoding="utf-8"`

**1.4** Run `uv sync` to install dependencies.

**Acceptance criteria:**
- `pyproject.toml` exists with httpx, rich, python-dotenv dependencies
- `.env.example` exists with `GOOGLE_MAPS_API_KEY` placeholder
- `places.py` has `BusinessResult` dataclass and `search_businesses` function
- `search_businesses` uses httpx to call Google Places API
- Missing fields default to safe values (no crashes on partial API responses)
- `uv sync` completes without error

**Validation commands:**
```bash
uv sync
rg -q "class BusinessResult" places.py
rg -q "def search_businesses" places.py
rg -q "httpx" places.py
rg -q "GOOGLE_MAPS_API_KEY" .env.example
test -f pyproject.toml
```

---

### Task 2: CLI entry point + rich display

**2.1** Create `main.py`:

- Uses `argparse` for CLI args:
  - `--type` (required): business type to search (e.g., "coffee shops", "dentists")
  - `--area` (required): geographic area (e.g., "Brooklyn, NY", "London")
  - `--limit` (optional, default 10): max results
- Loads API key from `.env` using `python-dotenv`
- If no API key found, prints clear error message and exits with code 1
- Calls `search_businesses()` from `places.py`
- If API call fails (network error, bad key), catches exception, prints user-friendly error, exits 1
- Displays results using `rich.table.Table`:
  - Title: `"Top {n} {type} in {area}"`
  - Columns: `#`, `Name`, `Rating`, `Reviews`, `Address`, `Price Level`
  - Rating column: show as `"4.5 ★"` format (use asterisk, not emoji)
  - If no results found, print `"No businesses found for '{type}' in '{area}'"`

**Acceptance criteria:**
- `main.py` exists with argparse CLI
- `--type` and `--area` are required args
- API key loaded from `.env` via python-dotenv
- Missing API key prints error and exits 1
- Results displayed in a rich Table with all 6 columns
- `uv run python main.py --help` exits 0

**Validation commands:**
```bash
rg -q "argparse" main.py
rg -q "add_argument.*--type" main.py
rg -q "add_argument.*--area" main.py
rg -q "dotenv" main.py
rg -q "rich" main.py
rg -q "Table" main.py
uv run python main.py --help
```

## Completion Criteria

- [ ] `uv sync` — installs all dependencies without error
- [ ] `places.py` — has `BusinessResult` dataclass + `search_businesses()` function
- [ ] `main.py` — has argparse CLI with `--type`, `--area`, `--limit` flags
- [ ] `main.py` — loads API key from `.env`, errors gracefully if missing
- [ ] `main.py` — displays results in rich Table
- [ ] `uv run python main.py --help` — exits 0
- [ ] All validation commands pass
