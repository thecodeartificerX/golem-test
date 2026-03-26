"""Google Places API client for business search."""

from dataclasses import dataclass

import httpx

PRICE_LEVEL_MAP: dict[str, str] = {
    "PRICE_LEVEL_FREE": "Free",
    "PRICE_LEVEL_INEXPENSIVE": "$",
    "PRICE_LEVEL_MODERATE": "$$",
    "PRICE_LEVEL_EXPENSIVE": "$$$",
    "PRICE_LEVEL_VERY_EXPENSIVE": "$$$$",
}


@dataclass
class BusinessResult:
    name: str
    rating: float
    review_count: int
    address: str
    price_level: str


def search_businesses(api_key: str, business_type: str, area: str, limit: int = 10) -> list[BusinessResult]:
    """Search for businesses using the Google Places Text Search (New) API.

    Args:
        api_key: Google Maps API key.
        business_type: Type of business to search for (e.g. "coffee shops").
        area: Geographic area to search in (e.g. "downtown Seattle").
        limit: Maximum number of results to return (capped at 20 by API).

    Returns:
        List of BusinessResult objects.

    Raises:
        httpx.HTTPStatusError: If the API returns an error status code.
    """
    url: str = "https://places.googleapis.com/v1/places:searchText"
    headers: dict[str, str] = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": api_key,
        "X-Goog-FieldMask": "places.displayName,places.formattedAddress,places.rating,places.userRatingCount,places.priceLevel",
    }
    body: dict[str, str | int] = {
        "textQuery": f"{business_type} in {area}",
        "pageSize": min(limit, 20),
    }

    response: httpx.Response = httpx.post(url, headers=headers, json=body, timeout=30)
    response.raise_for_status()

    data: dict[str, list[dict[str, object]]] = response.json()
    results: list[BusinessResult] = []

    for place in data.get("places", []):
        display_name: dict[str, str] = place.get("displayName", {})  # type: ignore[assignment]
        name: str = display_name.get("text", "Unknown")
        rating: float = float(place.get("rating", 0.0))  # type: ignore[arg-type]
        review_count: int = int(place.get("userRatingCount", 0))  # type: ignore[arg-type]
        address: str = str(place.get("formattedAddress", "N/A"))
        price_level: str = PRICE_LEVEL_MAP.get(str(place.get("priceLevel", "")), "N/A")

        results.append(
            BusinessResult(
                name=name,
                rating=rating,
                review_count=review_count,
                address=address,
                price_level=price_level,
            )
        )

    return results[:limit]
