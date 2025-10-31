"""location_mcp.py

Simple Model Context Provider (MCP) that returns the current public IP-based
location when run. This intentionally is not a web framework; it's a small
script that fetches geolocation from ipinfo.io and prints JSON to stdout.

Usage:
    python location_mcp.py

Output (example):
    {
      "ip": "203.0.113.45",
      "city": "San Francisco",
      "region": "California",
      "country": "US",
      "loc": {
        "latitude": 37.7749,
        "longitude": -122.4194
      },
      "raw": { ... }
    }
"""
from __future__ import annotations

import json
import sys
from typing import Any, Dict

try:
    import requests
except Exception:  # pragma: no cover - if requests not installed
    requests = None  # type: ignore


IPINFO_URL = "https://ipinfo.io/json"


def fetch_ipinfo(timeout: float = 5.0) -> Dict[str, Any]:
    """Fetch geolocation information from ipinfo.io.

    Returns a dict with the raw response from the service. If the response
    contains a `loc` field, it's split into latitude/longitude floats.
    """
    if requests is None:
        raise RuntimeError(
            "The 'requests' library is required. Install with: pip install requests"
        )

    resp = requests.get(IPINFO_URL, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()

    # Parse `loc` field if present (format: "lat,long")
    loc = data.get("loc")
    if isinstance(loc, str) and "," in loc:
        try:
            lat_s, lon_s = loc.split(",", 1)
            data["loc"] = {
                "latitude": float(lat_s.strip()),
                "longitude": float(lon_s.strip()),
            }
        except Exception:
            # keep original loc string if parsing fails
            pass

    return data


def build_location_payload(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Build a compact payload focused on the most relevant fields."""
    payload: Dict[str, Any] = {}
    for k in ("ip", "city", "region", "country"):
        if k in raw:
            payload[k] = raw[k]

    # loc may already be parsed into dict by fetch_ipinfo
    loc = raw.get("loc")
    if isinstance(loc, dict) and "latitude" in loc and "longitude" in loc:
        payload["loc"] = {"latitude": loc["latitude"], "longitude": loc["longitude"]}
    elif isinstance(loc, str):
        payload["loc"] = {"raw": loc}

    payload["raw"] = raw
    return payload


def get_current_location() -> Dict[str, Any]:
    """High-level helper: fetch and build location payload.

    Raises RuntimeError on failures with a helpful message.
    """
    try:
        raw = fetch_ipinfo()
    except Exception as exc:
        raise RuntimeError(f"Failed to get location: {exc}") from exc

    return build_location_payload(raw)


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    # no CLI flags for this simple implementation; keep for future extension
    try:
        payload = get_current_location()
    except RuntimeError as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2

    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
