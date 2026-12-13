"""Optional free live exchange-rate lookup (Frankfurter / ECB) with explicit manual fallback."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict

import httpx

from app.config import settings


async def fetch_usd_inr_rate() -> Dict[str, Any]:
    """Fetch live USD->INR reference rate from Frankfurter (free, no API key), or report unavailability."""
    if not settings.enable_live_exchange_rate:
        return {
            "available": False,
            "rate": None,
            "source": "Live lookup disabled in configuration; use manual entry",
            "checked_at": datetime.now(timezone.utc).isoformat(),
            "is_live": False,
        }
    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            resp = await client.get("https://api.frankfurter.app/latest", params={"from": "USD", "to": "INR"})
            resp.raise_for_status()
            data = resp.json()
            rate = data.get("rates", {}).get("INR")
            if rate:
                return {
                    "available": True,
                    "rate": round(float(rate), 4),
                    "date": data.get("date"),
                    "source": "Frankfurter API (European Central Bank reference rate - verify bank TT buying rate before quoting)",
                    "checked_at": datetime.now(timezone.utc).isoformat(),
                    "is_live": True,
                }
    except Exception as exc:
        return {
            "available": False,
            "rate": None,
            "source": f"Live rate unavailable ({type(exc).__name__}); enter your bank's USD/INR TT buying rate manually",
            "checked_at": datetime.now(timezone.utc).isoformat(),
            "is_live": False,
        }

    return {
        "available": False,
        "rate": None,
        "source": "Exchange rate response incomplete; enter manually",
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "is_live": False,
    }
