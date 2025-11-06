from __future__ import annotations

import sys
import json
import requests
from typing import Any



IPINFO_URL = "https://ipinfo.io/json"


def fetch_geolocation(timeout: float = 5.0) -> dict[str, Any]:
    if requests is None:
        raise RuntimeError(
            "The 'requests' library is required. Install with: pip install requests"
        )

    resp = requests.get(IPINFO_URL, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    return data


def parse_coordinates(raw: dict[str, Any]) -> dict[str, Any]:
    loc = raw.get("loc")
    if isinstance(loc, str) and "," in loc:
        try:
            lat_s, lon_s = loc.split(",", 1)
            raw["loc"] = {
                "latitude": float(lat_s.strip()),
                "longitude": float(lon_s.strip()),
            }
        except Exception:
            pass
    return raw


def extract_fields(raw: dict[str, Any]) -> dict[str, Any]:
    payload: dict[str, Any] = {}
    for k in ("ip", "city", "region", "country"):
        if k in raw:
            payload[k] = raw[k]
    return payload


def format_location(raw: dict[str, Any]) -> dict[str, Any]:
    loc = raw.get("loc")
    if isinstance(loc, dict) and "latitude" in loc and "longitude" in loc:
        return {"latitude": loc["latitude"], "longitude": loc["longitude"]}
    elif isinstance(loc, str):
        return {"raw": loc}
    return {}


def build_payload(raw: dict[str, Any]) -> dict[str, Any]:
    payload = extract_fields(raw)
    payload["loc"] = format_location(raw)
    payload["raw"] = raw
    return payload


def get_location() -> dict[str, Any]:
    try:
        raw = fetch_geolocation()
        raw = parse_coordinates(raw)
        return build_payload(raw)
    except Exception as exc:
        raise RuntimeError(f"Failed to get location: {exc}") from exc


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    try:
        payload = get_location()
        print(json.dumps(payload, indent=2))
        return 0
    except RuntimeError as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
