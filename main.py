"""CLI entry point for Google Places business search."""

import argparse
import os
import sys

from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

from places import BusinessResult, search_businesses


def main() -> None:
    """Search Google Places for businesses and display results in a table."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description="Search Google Places for businesses")
    parser.add_argument("--type", required=True, type=str, help="business type to search")
    parser.add_argument("--area", required=True, type=str, help="geographic area")
    parser.add_argument("--limit", type=int, default=10, help="max results (default: 10)")
    args: argparse.Namespace = parser.parse_args()

    load_dotenv()
    api_key: str | None = os.getenv("GOOGLE_MAPS_API_KEY")
    if not api_key:
        print("Error: GOOGLE_MAPS_API_KEY not found. Create a .env file with your API key.", file=sys.stderr)
        sys.exit(1)

    try:
        results: list[BusinessResult] = search_businesses(api_key, args.type, args.area, args.limit)
    except Exception as e:  # noqa: BLE001
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    if not results:
        print(f"No businesses found for '{args.type}' in '{args.area}'")
        return

    table: Table = Table(title=f"Top {len(results)} {args.type} in {args.area}")
    table.add_column("#", justify="right", style="dim")
    table.add_column("Name", style="cyan", no_wrap=True)
    table.add_column("Rating", justify="right", style="magenta")
    table.add_column("Reviews", justify="right")
    table.add_column("Address")
    table.add_column("Price Level", justify="center")

    for i, r in enumerate(results, start=1):
        table.add_row(str(i), r.name, f"{r.rating} ★", str(r.review_count), r.address, r.price_level)

    Console().print(table)


if __name__ == "__main__":
    main()
