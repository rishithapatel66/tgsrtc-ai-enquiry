"""Live TGSRTC GTFS & GTFS-Realtime client powered by api.reclaim.city (open, read-only, no key)."""

from __future__ import annotations

import json
import re
import threading
import time
import urllib.parse
import urllib.request
from typing import Any

BASE_API = "https://api.reclaim.city/transit/v1"
DEFAULT_STOP_LAT = 17.32800
DEFAULT_STOP_LON = 78.52600
DEFAULT_STOP_NAME = "Lalitha Nagar X Road"
DEFAULT_MAP_URL = f"https://maps.reclaim.city/tgsrtc/?stop={DEFAULT_STOP_LAT:.5f},{DEFAULT_STOP_LON:.5f}"
USER_AGENT = "TGSRTC-Mithra-AI/1.0"
DEFAULT_TIMEOUT = 4.5

_CACHE_LOCK = threading.Lock()
_CACHE: dict[str, tuple[float, Any]] = {}
_TTS_LOCK = threading.Lock()
_TTS_CACHE: dict[tuple[str, str], bytes] = {}


def _get_cached_json(path: str, params: dict[str, Any], ttl_sec: float = 30.0, timeout: float = DEFAULT_TIMEOUT) -> Any | None:
    clean_params = {k: v for k, v in params.items() if v is not None and str(v).strip() != ""}
    qs = urllib.parse.urlencode(clean_params)
    url = f"{BASE_API}{path}?{qs}" if qs else f"{BASE_API}{path}"
    now = time.time()

    with _CACHE_LOCK:
        hit = _CACHE.get(url)
        if hit and (now - hit[0]) < ttl_sec:
            return hit[1]

    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        with _CACHE_LOCK:
            _CACHE[url] = (now, data)
            # Keep cache compact
            if len(_CACHE) > 250:
                oldest_key = min(_CACHE, key=lambda k: _CACHE[k][0])
                _CACHE.pop(oldest_key, None)
        return data
    except Exception:
        # Serve stale cached data if available rather than hard failing
        with _CACHE_LOCK:
            if hit:
                return hit[1]
        return None


def get_feed_summary() -> dict[str, Any]:
    """Quick live fleet summary (cached 25s)."""
    data = _get_cached_json("/buses", {"system": "tgsrtc", "limit": 1}, ttl_sec=25.0, timeout=3.5)
    if not data:
        return {
            "online": False,
            "live_buses": 0,
            "feed_age_s": None,
            "map_url": DEFAULT_MAP_URL,
            "default_stop": {
                "name": DEFAULT_STOP_NAME,
                "lat": DEFAULT_STOP_LAT,
                "lon": DEFAULT_STOP_LON,
                "url": DEFAULT_MAP_URL,
            },
        }
    return {
        "online": True,
        "live_buses": int(data.get("matched") or 0),
        "feed_age_s": data.get("feed_age_s"),
        "source": "api.reclaim.city/transit/v1",
        "map_url": DEFAULT_MAP_URL,
        "default_stop": {
            "name": DEFAULT_STOP_NAME,
            "lat": DEFAULT_STOP_LAT,
            "lon": DEFAULT_STOP_LON,
            "url": DEFAULT_MAP_URL,
        },
    }


def fetch_live_buses(
    route: str | None = None,
    bus: str | None = None,
    lat: float | None = None,
    lon: float | None = None,
    radius_m: int | None = None,
    limit: int = 20,
) -> dict[str, Any] | None:
    params: dict[str, Any] = {"system": "tgsrtc", "limit": min(100, max(1, limit))}
    if route:
        params["route"] = route.strip()
    if bus:
        params["bus"] = bus.strip()
    if lat is not None and lon is not None:
        params["lat"] = round(lat, 5)
        params["lon"] = round(lon, 5)
        params["radius_m"] = radius_m or 10000
    return _get_cached_json("/buses", params, ttl_sec=20.0)


def find_stops(q: str = "", lat: float | None = None, lon: float | None = None, limit: int = 6) -> dict[str, Any] | None:
    params: dict[str, Any] = {"system": "tgsrtc", "limit": min(25, max(1, limit))}
    if q:
        params["q"] = q.strip()
    if lat is not None and lon is not None:
        params["lat"] = round(lat, 5)
        params["lon"] = round(lon, 5)
    return _get_cached_json("/stops", params, ttl_sec=120.0)


def get_departures(stop: str, route: str | None = None, to: str | None = None, limit: int = 6) -> dict[str, Any] | None:
    params: dict[str, Any] = {"system": "tgsrtc", "stop": stop.strip(), "limit": min(20, max(1, limit))}
    if route:
        params["route"] = route.strip()
    if to:
        params["to"] = to.strip()
    return _get_cached_json("/departures", params, ttl_sec=30.0)


def plan_trip(origin: str, dest: str, max_opts: int = 3) -> dict[str, Any] | None:
    params: dict[str, Any] = {
        "system": "tgsrtc",
        "from": origin.strip(),
        "to": dest.strip(),
        "max": min(5, max(1, max_opts)),
    }
    return _get_cached_json("/plan", params, ttl_sec=45.0, timeout=5.5)


def get_route_info(route_no: str, limit_stops: int = 12) -> dict[str, Any] | None:
    params: dict[str, Any] = {
        "system": "tgsrtc",
        "route": route_no.strip(),
        "limit_stops": min(50, max(2, limit_stops)),
    }
    return _get_cached_json("/route", params, ttl_sec=300.0)


def get_alerts(limit: int = 5) -> dict[str, Any] | None:
    return _get_cached_json("/alerts", {"system": "tgsrtc", "limit": limit}, ttl_sec=120.0)


def _split_tts_chunks(text: str, max_len: int = 165) -> list[str]:
    cleaned = re.sub(r"\s+", " ", (text or "").replace("•", ",").replace("→", " to ")).strip()
    if not cleaned:
        return []
    # Split gently on sentence boundaries first, then spaces if a sentence is too long
    parts = re.split(r"(?<=[.!?।])\s+", cleaned)
    chunks: list[str] = []
    cur = ""
    for part in parts:
        if not part:
            continue
        if len(part) > max_len:
            if cur:
                chunks.append(cur)
                cur = ""
            words = part.split(" ")
            for w in words:
                if len(cur) + len(w) + 1 <= max_len:
                    cur = f"{cur} {w}".strip()
                else:
                    if cur:
                        chunks.append(cur)
                    cur = w[:max_len]
        elif len(cur) + len(part) + 1 <= max_len:
            cur = f"{cur} {part}".strip()
        else:
            if cur:
                chunks.append(cur)
            cur = part
    if cur:
        chunks.append(cur)
    return chunks[:8]  # Cap at ~8 chunks (~1300 chars) for fast response


def synthesize_tts_mp3(text: str, lang: str = "en") -> bytes | None:
    """Fetch multilingual MP3 voice-over audio (Telugu/English/Hindi) with zero dependencies."""
    norm_lang = (lang or "en").lower().split("-")[0]
    if norm_lang not in ("te", "en", "hi"):
        norm_lang = "en"
    tl = "en-IN" if norm_lang == "en" else norm_lang
    key = (norm_lang, (text or "").strip()[:1300])
    if not key[1]:
        return None

    with _TTS_LOCK:
        cached = _TTS_CACHE.get(key)
        if cached:
            return cached

    chunks = _split_tts_chunks(key[1], max_len=165)
    if not chunks:
        return None

    audio_parts: list[bytes] = []
    for chunk in chunks:
        qs = urllib.parse.urlencode({
            "ie": "UTF-8",
            "client": "tw-ob",
            "tl": tl,
            "q": chunk,
        })
        url = f"https://translate.google.com/translate_tts?{qs}"
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Referer": "https://translate.google.com/",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=6.0) as resp:
                data = resp.read()
                if data:
                    audio_parts.append(data)
        except Exception:
            return None

    if not audio_parts:
        return None
    full_audio = b"".join(audio_parts)
    with _TTS_LOCK:
        if len(_TTS_CACHE) > 80:
            _TTS_CACHE.pop(next(iter(_TTS_CACHE)), None)
        _TTS_CACHE[key] = full_audio
    return full_audio
