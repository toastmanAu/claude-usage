"""
fxrate.py - live USD->AUD rate with caching and offline fallback.

Primary source: Frankfurter (ECB reference rates, no API key), with
open.er-api.com as a secondary. Fetches are cached in-process so the
dashboard's auto-refresh doesn't hammer the FX API.

Environment overrides:
  CLAUDE_USAGE_AUD_URL   single source URL (JSON with .rates.AUD)
  CLAUDE_USAGE_AUD_RATE  offline fallback value when every fetch fails
  CLAUDE_USAGE_AUD_TTL   cache lifetime in seconds (default 3600)
"""

import json
import os
import time
import urllib.request

_UA = {"User-Agent": "claude-usage/1.0 (+local dashboard)"}

# (url, path-into-json) pairs, tried in order until one yields a positive rate.
_SOURCES = (
    ("https://api.frankfurter.app/latest?from=USD&to=AUD", ("rates", "AUD")),
    ("https://open.er-api.com/v6/latest/USD",              ("rates", "AUD")),
)

_FALLBACK_RATE = float(os.environ.get("CLAUDE_USAGE_AUD_RATE", "1.52"))
_CACHE_TTL = int(os.environ.get("CLAUDE_USAGE_AUD_TTL", "3600"))
_cache = {"rate": None, "ts": 0.0}


def _dig(data, path):
    for key in path:
        data = data[key]
    return data


def _fetch_once():
    override = os.environ.get("CLAUDE_USAGE_AUD_URL")
    sources = ((override, ("rates", "AUD")),) if override else _SOURCES
    for url, path in sources:
        try:
            req = urllib.request.Request(url, headers=_UA)
            with urllib.request.urlopen(req, timeout=5) as resp:
                rate = float(_dig(json.load(resp), path))
            if rate > 0:
                return rate
        except Exception:
            continue  # try the next source
    return None


def get_aud_rate():
    """USD->AUD, fetched live and cached. Falls back to the last good value,
    then CLAUDE_USAGE_AUD_RATE, then 1.52 when offline."""
    now = time.time()
    if _cache["rate"] is not None and now - _cache["ts"] < _CACHE_TTL:
        return _cache["rate"]
    rate = _fetch_once()
    if rate is not None:
        _cache["rate"] = rate
        _cache["ts"] = now
        return rate
    return _cache["rate"] if _cache["rate"] is not None else _FALLBACK_RATE
