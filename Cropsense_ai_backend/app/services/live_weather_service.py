"""
CropSense AI — Live Weather Service

Fetches current weather and forecasts from Open-Meteo (no API key required).
Open-Meteo returns hourly timestamps in the location's local time when
``timezone=auto`` is used; those timestamps must not be interpreted as UTC.
"""

from __future__ import annotations

import asyncio
import logging
import math
import os
import re
import time
import unicodedata
from collections import OrderedDict
from datetime import datetime, timedelta, timezone
from typing import Any, Awaitable, Callable
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import httpx

logger = logging.getLogger(__name__)

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"

REQUEST_TIMEOUT_SECONDS = 20.0
GEOCODING_TIMEOUT_SECONDS = 10.0
CACHE_TTL_SECONDS = 600
FORECAST_CACHE_TTL_SECONDS = 1800
GEOCODING_CACHE_TTL_SECONDS = 86400
CACHE_MAX_ENTRIES = 256
STALE_CACHE_MAX_AGE_SECONDS = 3600

# Ordered so the least-recently-used entry can be evicted at the bound.
_cache: OrderedDict[str, tuple[Any, float]] = OrderedDict()
_inflight: dict[str, asyncio.Task[Any]] = {}


class WeatherServiceError(RuntimeError):
    """The weather provider is unavailable or returned unusable data."""


class LocationNotFoundError(ValueError):
    """The geocoding provider found no matching location."""


class LocationAmbiguousError(ValueError):
    """More than one equally good location matches the query."""


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def sanitize_proxy_environment() -> None:
    """Normalize IPv6 loopback NO_PROXY tokens rejected by httpx 0.29.

    Windows and some proxy tools supply both ``::1`` and ``[::1]``. httpx
    0.29 handles the bare form but treats the bracketed form as a hostname,
    producing an invalid URL pattern such as ``:1]``. Normalize both forms to
    the bare token. Configured proxies and certificate settings remain intact
    and ``trust_env`` stays enabled.
    """

    for variable in ("NO_PROXY", "no_proxy"):
        raw = os.environ.get(variable)
        if raw is None:
            continue
        entries = raw.split(",")
        normalized = [
            "::1" if entry.strip() in {"::1", "[::1]"} else entry
            for entry in entries
        ]
        if normalized != entries:
            os.environ[variable] = ",".join(normalized)


def _new_async_client(timeout: float) -> httpx.AsyncClient:
    sanitize_proxy_environment()
    return httpx.AsyncClient(timeout=timeout)


def _cache_get(key: str, ttl: float) -> Any | None:
    entry = _cache.get(key)
    if entry is None:
        return None
    value, cached_at = entry
    if time.monotonic() - cached_at > ttl:
        return None
    _cache.move_to_end(key)
    return value


def _cache_set(key: str, value: Any) -> None:
    _cache[key] = (value, time.monotonic())
    _cache.move_to_end(key)
    while len(_cache) > CACHE_MAX_ENTRIES:
        _cache.popitem(last=False)


def _clear_cache() -> None:
    _cache.clear()
    _inflight.clear()


def _consume_task_exception(task: asyncio.Task[Any]) -> None:
    if task.cancelled():
        return
    # Retrieving the exception avoids warnings if every awaiter was cancelled.
    task.exception()


async def _cached_fetch(
    key: str,
    ttl: float,
    fetcher: Callable[[], Awaitable[Any]],
) -> Any:
    cached = _cache_get(key, ttl)
    if cached is not None:
        return cached

    task = _inflight.get(key)
    if task is None:
        async def load_and_cache() -> Any:
            value = await fetcher()
            _cache_set(key, value)
            return value

        task = asyncio.create_task(load_and_cache())
        _inflight[key] = task
        task.add_done_callback(_consume_task_exception)

    try:
        # One caller being cancelled must not cancel the shared provider call.
        return await asyncio.shield(task)
    except WeatherServiceError:
        entry = _cache.get(key)
        if entry is not None:
            value, cached_at = entry
            if time.monotonic() - cached_at <= max(ttl, STALE_CACHE_MAX_AGE_SECONDS):
                _cache.move_to_end(key)
                logger.warning("Serving stale cached value for %s after provider failure", key)
                return value
        raise
    finally:
        if _inflight.get(key) is task:
            del _inflight[key]


async def _fetch_provider_json(
    url: str,
    params: dict[str, Any],
    timeout: float,
    service_label: str,
) -> dict[str, Any]:
    try:
        async with _new_async_client(timeout) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            payload = response.json()
    except httpx.TimeoutException as exc:
        raise WeatherServiceError(
            f"{service_label} service timed out. Please try again."
        ) from exc
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        raise WeatherServiceError(
            f"{service_label} provider returned HTTP {status}. Please try again."
        ) from exc
    except httpx.InvalidURL as exc:
        raise WeatherServiceError(
            f"{service_label} service could not configure its network connection."
        ) from exc
    except httpx.HTTPError as exc:
        raise WeatherServiceError(
            f"{service_label} provider request failed. Please try again."
        ) from exc
    except ValueError as exc:
        raise WeatherServiceError(
            f"{service_label} provider returned invalid JSON."
        ) from exc

    if not isinstance(payload, dict):
        raise WeatherServiceError(f"{service_label} provider returned invalid data.")
    if payload.get("error"):
        reason = payload.get("reason") or "Unknown error"
        raise WeatherServiceError(f"{service_label} provider error: {reason}")
    return payload


_WMO_CONDITIONS: dict[int, tuple[str, str]] = {
    0: ("Clear Sky", "☀️"),
    1: ("Mainly Clear", "🌤️"),
    2: ("Partly Cloudy", "⛅"),
    3: ("Overcast", "☁️"),
    45: ("Fog", "🌫️"),
    48: ("Depositing Rime Fog", "🌫️"),
    51: ("Light Drizzle", "🌦️"),
    53: ("Moderate Drizzle", "🌦️"),
    55: ("Dense Drizzle", "🌦️"),
    56: ("Light Freezing Drizzle", "🌧️"),
    57: ("Dense Freezing Drizzle", "🌧️"),
    61: ("Slight Rain", "🌧️"),
    63: ("Moderate Rain", "🌧️"),
    65: ("Heavy Rain", "🌧️"),
    66: ("Light Freezing Rain", "🌧️"),
    67: ("Heavy Freezing Rain", "🌧️"),
    71: ("Slight Snowfall", "❄️"),
    73: ("Moderate Snowfall", "❄️"),
    75: ("Heavy Snowfall", "❄️"),
    77: ("Snow Grains", "❄️"),
    80: ("Slight Rain Showers", "🌦️"),
    81: ("Moderate Rain Showers", "🌧️"),
    82: ("Violent Rain Showers", "🌧️"),
    85: ("Slight Snow Showers", "🌨️"),
    86: ("Heavy Snow Showers", "🌨️"),
    95: ("Thunderstorm", "⛈️"),
    96: ("Thunderstorm with Slight Hail", "⛈️"),
    97: ("Thunderstorm with Hail", "⛈️"),
    99: ("Thunderstorm with Heavy Hail", "⛈️"),
}


def _weather_condition_from_wmo(code: int | None) -> tuple[str, str]:
    if code is None:
        return "Unavailable", "🌡️"
    return _WMO_CONDITIONS.get(code, ("Unknown", "🌡️"))


def _wind_direction_label(degrees: float | None) -> str:
    if degrees is None or not math.isfinite(degrees):
        return "N/A"
    directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    return directions[round(degrees / 45) % 8]


def _safe_number(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _safe_int(value: Any) -> int | None:
    number = _safe_number(value)
    return int(number) if number is not None else None


def _safe_bool(value: Any) -> bool | None:
    if isinstance(value, bool):
        return value
    if value in (0, 1) and not isinstance(value, bool):
        return bool(value)
    return None


def _safe_round(value: Any, decimals: int = 0) -> Any:
    number = _safe_number(value)
    if number is None:
        return None
    return round(number, decimals) if decimals > 0 else round(number)


def _series_value(container: dict[str, Any], key: str, index: int) -> Any:
    values = container.get(key)
    if not isinstance(values, list) or index >= len(values):
        return None
    return values[index]


def _first_string(values: Any) -> str | None:
    if isinstance(values, list) and values and isinstance(values[0], str):
        return values[0]
    return None


from app.services.location_registry import (
    normalize_label,
    strip_administrative_noise,
    are_location_aliases,
    get_aliases_for_name,
    get_canonical_state,
    is_ambiguous_across_states,
    get_ambiguous_states,
    get_district_reference,
    resolve_pin_code,
    parse_location_query,
)


_PROVIDER_CANONICAL_ALIASES: dict[str, tuple[str, tuple[str, ...]]] = {
    "bangalore": ("Bengaluru", ("Karnataka",)),
    "bengaluru": ("Bengaluru", ("Karnataka",)),
    "560001": ("Bengaluru", ("Karnataka",)),
    "pin 560001": ("Bengaluru", ("Karnataka",)),
    "pin code 560001": ("Bengaluru", ("Karnataka",)),
}


def _prepare_geocode_query(query: str) -> tuple[str, list[str]]:
    raw = query.strip()
    if not raw:
        raise LocationNotFoundError("A location name, district, state, or PIN code is required.")

    full_key = normalize_label(raw)
    if full_key in _PROVIDER_CANONICAL_ALIASES:
        name, qualifiers = _PROVIDER_CANONICAL_ALIASES[full_key]
        return name, list(qualifiers)

    parts = [part.strip() for part in raw.split(",") if part.strip()]
    first_key = normalize_label(parts[0])
    if first_key in _PROVIDER_CANONICAL_ALIASES:
        name, default_qualifiers = _PROVIDER_CANONICAL_ALIASES[first_key]
        qualifiers = parts[1:] or list(default_qualifiers)
        return name, qualifiers

    parsed = parse_location_query(raw)
    place_name = parsed.get("place_name") or raw
    state = parsed.get("state")
    qualifiers = []
    if state:
        qualifiers.append(state)
    
    for p in parts[1:]:
        p_canon = get_canonical_state(p)
        if p_canon:
            if p_canon not in qualifiers:
                qualifiers.append(p_canon)
        elif normalize_label(p) not in {"in", "india", "bharat"}:
            qualifiers.append(p)

    return place_name, qualifiers


def _valid_coordinates(result: dict[str, Any]) -> tuple[float, float] | None:
    latitude = _safe_number(result.get("latitude"))
    longitude = _safe_number(result.get("longitude"))
    if latitude is None or longitude is None:
        return None
    if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
        return None
    return latitude, longitude


def _score_geocode_result(
    result: dict[str, Any],
    query_name: str,
    qualifiers: list[str],
) -> int | None:
    if str(result.get("country_code", "")).strip().upper() != "IN":
        return None
    if _valid_coordinates(result) is None:
        return None

    normalized_name = normalize_label(query_name)
    stripped_name = strip_administrative_noise(query_name)

    result_name = normalize_label(result.get("name"))
    result_stripped = strip_administrative_noise(result.get("name") or "")

    admin1 = normalize_label(result.get("admin1"))
    admin2 = normalize_label(result.get("admin2"))
    admin2_stripped = strip_administrative_noise(result.get("admin2") or "")
    admin3 = normalize_label(result.get("admin3"))
    country = normalize_label(result.get("country"))

    # Name matching with aliases and administrative noise stripping
    if normalized_name == result_name or (stripped_name and stripped_name == result_stripped):
        score = 120
    elif are_location_aliases(normalized_name, result_name) or are_location_aliases(stripped_name, result_stripped):
        score = 115
    elif normalized_name in {admin2, admin3} or stripped_name in {admin2_stripped, admin3}:
        score = 100
    elif are_location_aliases(normalized_name, admin2) or are_location_aliases(stripped_name, admin2_stripped):
        score = 98
    elif normalized_name == admin1 or are_location_aliases(normalized_name, admin1):
        score = 90
    else:
        # Check if query matches any alias of result
        if are_location_aliases(query_name, str(result.get("name") or "")):
            score = 110
        else:
            return None

    # Qualifier validation
    admin_values = {admin1, admin2, admin2_stripped, admin3}
    for qualifier in qualifiers:
        normalized_qualifier = normalize_label(qualifier)
        canonical_qualifier = get_canonical_state(qualifier)
        matched = False
        if normalized_qualifier in admin_values:
            matched = True
        elif canonical_qualifier and normalize_label(canonical_qualifier) == admin1:
            matched = True
        elif any(are_location_aliases(normalized_qualifier, av) for av in admin_values if av):
            matched = True
        elif normalized_qualifier in {"in", "india", "bharat"} and country in {"in", "india"}:
            score += 10
            continue

        if matched:
            score += 50
        else:
            # A supplied state/admin qualifier is authoritative.
            return None
    return score


def _select_geocode_result(
    results: list[Any],
    query_name: str,
    qualifiers: list[str],
) -> dict[str, Any]:
    candidates: list[tuple[int, dict[str, Any]]] = []
    for result in results:
        if not isinstance(result, dict):
            continue
        score = _score_geocode_result(result, query_name, qualifiers)
        if score is not None:
            candidates.append((score, result))

    if not candidates:
        raise LocationNotFoundError(
            "Location not found in India. Please try a city, district, state, or PIN code."
        )

    candidates.sort(key=lambda candidate: candidate[0], reverse=True)
    best_score, best = candidates[0]
    tied = [result for score, result in candidates if score == best_score]
    best_coordinates = _valid_coordinates(best)
    distinct_coordinates = {
        (round(latitude, 4), round(longitude, 4))
        for result in tied
        if (coordinates := _valid_coordinates(result)) is not None
        for latitude, longitude in [coordinates]
    }
    if len(distinct_coordinates) > 1:
        raise LocationAmbiguousError(
            "Location is ambiguous within India. Please include the state or district."
        )
    return best


def _parse_coordinate_query(query: str) -> tuple[float, float] | None:
    text = query.strip()
    parts = [part.strip() for part in text.split(",")] if "," in text else text.split()
    if len(parts) != 2:
        return None

    values: list[float] = []
    for index, part in enumerate(parts):
        match = re.fullmatch(
            r"([+-]?(?:\d+(?:\.\d*)?|\.\d+|inf(?:inity)?|nan))\s*°?\s*([NSEW])?",
            part,
            re.IGNORECASE,
        )
        if match is None:
            return None
        value = float(match.group(1))
        direction = (match.group(2) or "").upper()
        if direction in {"S", "W"}:
            value = -abs(value)
        elif direction in {"N", "E"}:
            value = abs(value)
        if index == 0 and direction in {"E", "W"}:
            raise ValueError("The first coordinate must be a latitude.")
        if index == 1 and direction in {"N", "S"}:
            raise ValueError("The second coordinate must be a longitude.")
        values.append(value)

    latitude, longitude = values
    if (
        not math.isfinite(latitude)
        or not math.isfinite(longitude)
        or not -90 <= latitude <= 90
        or not -180 <= longitude <= 180
    ):
        raise ValueError(
            "Coordinates must be finite and within latitude -90..90 and longitude -180..180."
        )
    return latitude, longitude


async def geocode_location(query: str) -> dict[str, Any]:
    """Geocode an India location, district/state query, PIN alias, or coordinates."""
    raw_query = query.strip()
    if not raw_query:
        raise LocationNotFoundError("A location name, district, state, or PIN code is required.")

    cache_key = f"geocode:{normalize_label(raw_query)}"
    cached = _cache_get(cache_key, GEOCODING_CACHE_TTL_SECONDS)
    if cached is not None:
        return cached

    # 1. Parse coordinate queries directly
    coordinates = _parse_coordinate_query(raw_query)
    if coordinates is not None:
        latitude, longitude = coordinates
        latitude_label = f"{abs(latitude):.4f}°{'N' if latitude >= 0 else 'S'}"
        longitude_label = f"{abs(longitude):.4f}°{'E' if longitude >= 0 else 'W'}"
        result = {
            "latitude": latitude,
            "longitude": longitude,
            "display_name": f"{latitude_label}, {longitude_label}",
            "name": "Selected coordinates",
        }
        _cache_set(cache_key, result)
        return result

    # 2. Parse structured components via location_registry
    parsed = parse_location_query(raw_query)
    pin_code = parsed.get("pin_code")
    place_name = parsed.get("place_name") or raw_query
    detected_state = parsed.get("state")

    # 3. Check for cross-state ambiguity if no state qualification is present
    stripped_place = strip_administrative_noise(place_name)
    if not detected_state and is_ambiguous_across_states(stripped_place):
        ambiguous_states = get_ambiguous_states(stripped_place)
        states_str = " or ".join(ambiguous_states)
        raise LocationAmbiguousError(
            f"Location '{place_name}' is ambiguous across multiple states ({states_str}). "
            "Please include the state or district (e.g. '{place_name}, {ambiguous_states[0]}')."
        )
        ambiguous_states = get_ambiguous_states(stripped_place)
        states_str = " or ".join(ambiguous_states)
        raise LocationAmbiguousError(
            f"Location '{place_name}' is ambiguous across multiple states ({states_str}). "
            "Please include the state or district (e.g. '{place_name}, {ambiguous_states[0]}')."
        )

    # 5. Open-Meteo geocoding search with controlled fallback
    query_name, qualifiers = _prepare_geocode_query(raw_query)
    search_queries = [query_name]
    # Add alternate names / transliterations if available
    for alt in get_aliases_for_name(query_name):
        if alt not in search_queries:
            search_queries.append(alt)

    async def fetch() -> dict[str, Any]:
        last_error: Exception | None = None
        for q_name in search_queries:
            params = {
                "name": q_name,
                "count": "10",
                "language": "en",
                "format": "json",
                "countryCode": "IN",
            }
            try:
                data = await _fetch_provider_json(
                    GEOCODING_URL,
                    params,
                    GEOCODING_TIMEOUT_SECONDS,
                    "Geocoding",
                )
                results = data.get("results")
                if results is not None and not isinstance(results, list):
                    raise WeatherServiceError("Geocoding provider returned invalid data.")

                if results and isinstance(results, list):
                    best = _select_geocode_result(results, query_name, qualifiers)
                    coords = _valid_coordinates(best)
                    if coords:
                        parts: list[str] = []
                        for field in ("name", "admin3", "admin2", "admin1", "country"):
                            value = best.get(field)
                            if value and value not in parts:
                                parts.append(str(value))
                        return {
                            "latitude": coords[0],
                            "longitude": coords[1],
                            "display_name": ", ".join(parts[:4]),
                            "name": str(best.get("name") or query_name),
                        }
            except (WeatherServiceError, LocationAmbiguousError, LocationNotFoundError) as exc:
                if isinstance(exc, (WeatherServiceError, LocationAmbiguousError)):
                    raise
                last_error = exc

        # 6. Fallback: Check administrative district reference dataset if provider found no results
        district_ref = get_district_reference(place_name, detected_state)
        if district_ref:
            return {
                "latitude": district_ref["latitude"],
                "longitude": district_ref["longitude"],
                "display_name": district_ref["display_name"],
                "name": district_ref["name"],
            }

        # 7. Fallback: If query contained a PIN code, try PIN code map
        if pin_code:
            resolved_pin = resolve_pin_code(pin_code)
            if resolved_pin:
                return {
                    "latitude": resolved_pin["latitude"],
                    "longitude": resolved_pin["longitude"],
                    "display_name": resolved_pin["display_name"],
                    "name": resolved_pin["name"],
                }

        # 8. If nothing resolved
        if last_error and isinstance(last_error, LocationAmbiguousError):
            raise last_error
        raise LocationNotFoundError(
            f"Location '{raw_query}' not found in India. Please try a city, district, state, or PIN code."
        )

    return await _cached_fetch(cache_key, GEOCODING_CACHE_TTL_SECONDS, fetch)


def _required_current_number(current: dict[str, Any], field: str) -> float:
    value = _safe_number(current.get(field))
    if value is None:
        raise WeatherServiceError(
            f"Weather provider omitted required current field '{field}'."
        )
    return value


async def get_current_weather(latitude: float, longitude: float) -> dict[str, Any]:
    """Fetch normalized current conditions without inventing missing values."""

    cache_key = f"current:{latitude:.4f}:{longitude:.4f}"
    cached = _cache_get(cache_key, CACHE_TTL_SECONDS)
    if cached is not None:
        return cached

    params = {
        "latitude": str(latitude),
        "longitude": str(longitude),
        "current": ",".join([
            "temperature_2m",
            "apparent_temperature",
            "relative_humidity_2m",
            "precipitation",
            "rain",
            "weather_code",
            "cloud_cover",
            "wind_speed_10m",
            "wind_direction_10m",
            "wind_gusts_10m",
            "is_day",
        ]),
        "daily": "sunrise,sunset",
        "timezone": "auto",
        "forecast_days": "1",
    }

    async def fetch() -> dict[str, Any]:
        data = await _fetch_provider_json(
            FORECAST_URL, params, REQUEST_TIMEOUT_SECONDS, "Weather"
        )
        current = data.get("current")
        if not isinstance(current, dict) or not current:
            raise WeatherServiceError("Weather provider omitted current conditions.")
        daily = data.get("daily")
        if not isinstance(daily, dict):
            daily = {}

        temperature = _required_current_number(current, "temperature_2m")
        precipitation = _required_current_number(current, "precipitation")
        weather_code = _safe_int(current.get("weather_code"))
        condition, emoji = _weather_condition_from_wmo(weather_code)
        wind_direction_degrees = _safe_number(current.get("wind_direction_10m"))

        return {
            "temperature": round(temperature, 1),
            "feels_like": _safe_round(current.get("apparent_temperature"), 1),
            "humidity": _safe_int(current.get("relative_humidity_2m")),
            "precipitation": round(precipitation, 1),
            "rain": _safe_round(current.get("rain"), 1),
            "weather_code": weather_code,
            "condition": condition,
            "emoji": emoji,
            "cloud_cover": _safe_int(current.get("cloud_cover")),
            "wind_speed": _safe_round(current.get("wind_speed_10m"), 1),
            "wind_direction": _wind_direction_label(wind_direction_degrees),
            "wind_direction_degrees": wind_direction_degrees,
            "wind_gusts": _safe_round(current.get("wind_gusts_10m"), 1),
            "is_day": _safe_bool(current.get("is_day")),
            "sunrise": _first_string(daily.get("sunrise")),
            "sunset": _first_string(daily.get("sunset")),
            "observation_time": current.get("time") if isinstance(current.get("time"), str) else None,
            "timezone": data.get("timezone") if isinstance(data.get("timezone"), str) else None,
            "timezone_abbreviation": (
                data.get("timezone_abbreviation")
                if isinstance(data.get("timezone_abbreviation"), str) else None
            ),
        }

    return await _cached_fetch(cache_key, CACHE_TTL_SECONDS, fetch)


def _provider_timezone(data: dict[str, Any]) -> timezone:
    timezone_name = data.get("timezone")
    if isinstance(timezone_name, str) and timezone_name:
        try:
            return ZoneInfo(timezone_name)
        except (ZoneInfoNotFoundError, ValueError):
            logger.warning("Unknown provider timezone %r; using UTC offset", timezone_name)

    offset_seconds = _safe_number(data.get("utc_offset_seconds"))
    if offset_seconds is None:
        raise WeatherServiceError("Weather provider omitted timezone information.")
    try:
        return timezone(timedelta(seconds=offset_seconds))
    except (OverflowError, ValueError) as exc:
        raise WeatherServiceError("Weather provider returned an invalid UTC offset.") from exc


def _hourly_start_index(
    hourly: dict[str, Any],
    data: dict[str, Any],
    now_utc: datetime,
) -> int:
    times = hourly.get("time")
    if not isinstance(times, list) or not times:
        raise WeatherServiceError("Weather provider omitted hourly timestamps.")

    location_timezone = _provider_timezone(data)
    if now_utc.tzinfo is None:
        now_utc = now_utc.replace(tzinfo=timezone.utc)
    local_now = now_utc.astimezone(location_timezone)
    local_hour_start = local_now.replace(minute=0, second=0, microsecond=0)

    # Prefer provider epoch timestamps when available. This disambiguates the
    # repeated hour during a daylight-saving fall-back transition.
    unix_times = hourly.get("unixtime")
    if isinstance(unix_times, list) and len(unix_times) == len(times):
        target_timestamp = int(local_hour_start.timestamp())
        for index, value in enumerate(unix_times):
            timestamp = _safe_number(value)
            if timestamp is not None and timestamp >= target_timestamp:
                return index
    else:
        for index, value in enumerate(times):
            if not isinstance(value, str):
                continue
            try:
                parsed = datetime.fromisoformat(value)
            except ValueError:
                continue
            candidate = (
                parsed.replace(tzinfo=location_timezone)
                if parsed.tzinfo is None
                else parsed.astimezone(location_timezone)
            )
            if candidate >= local_hour_start:
                return index

    raise WeatherServiceError("Weather provider returned no current or future hourly data.")


def _parse_hour(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def _forecast_parts(
    data: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any], bool, bool]:
    daily = data.get("daily")
    hourly = data.get("hourly")
    if not isinstance(daily, dict):
        daily = {}
    if not isinstance(hourly, dict):
        hourly = {}
    daily_times = daily.get("time")
    hourly_times = hourly.get("time")
    has_daily = isinstance(daily_times, list) and bool(daily_times)
    has_hourly = isinstance(hourly_times, list) and bool(hourly_times)
    if not has_daily and not has_hourly:
        raise WeatherServiceError("Weather provider omitted forecast data.")
    if has_hourly:
        # Validate before caching so malformed timezone data is not retained.
        _provider_timezone(data)
    return daily, hourly, has_daily, has_hourly


def _build_forecast(
    data: dict[str, Any],
    fetched_at: str,
    now_utc: datetime,
) -> dict[str, Any]:
    daily, hourly, has_daily, has_hourly = _forecast_parts(data)

    daily_forecast: list[dict[str, Any]] = []
    if has_daily:
        daily_times = daily["time"]
        for index, day_string in enumerate(daily_times):
            parsed_day = _parse_hour(day_string)
            day_name = parsed_day.strftime("%A") if parsed_day else str(day_string)
            date_label = parsed_day.strftime("%b %d") if parsed_day else str(day_string)
            weather_code = _safe_int(_series_value(daily, "weather_code", index))
            condition, emoji = _weather_condition_from_wmo(weather_code)
            wind_direction = _safe_number(
                _series_value(daily, "wind_direction_10m_dominant", index)
            )
            daily_forecast.append({
                "date": str(day_string),
                "day": day_name,
                "date_label": date_label,
                "weather_code": weather_code,
                "condition": condition,
                "emoji": emoji,
                "temp_max": _safe_round(_series_value(daily, "temperature_2m_max", index), 1),
                "temp_min": _safe_round(_series_value(daily, "temperature_2m_min", index), 1),
                "feels_max": _safe_round(_series_value(daily, "apparent_temperature_max", index), 1),
                "feels_min": _safe_round(_series_value(daily, "apparent_temperature_min", index), 1),
                "precipitation_sum": _safe_round(_series_value(daily, "precipitation_sum", index), 1),
                "precipitation_probability": _safe_int(
                    _series_value(daily, "precipitation_probability_max", index)
                ),
                "wind_speed_max": _safe_round(_series_value(daily, "wind_speed_10m_max", index), 1),
                "wind_direction": _wind_direction_label(wind_direction),
                "sunrise": _series_value(daily, "sunrise", index),
                "sunset": _series_value(daily, "sunset", index),
            })

    hourly_forecast: list[dict[str, Any]] = []
    if has_hourly:
        hourly_times = hourly["time"]
        start_index = _hourly_start_index(hourly, data, now_utc)
        for index in range(start_index, min(start_index + 24, len(hourly_times))):
            hour_string = hourly_times[index]
            parsed_hour = _parse_hour(hour_string)
            hour_label = (
                parsed_hour.strftime("%I %p").lstrip("0")
                if parsed_hour else str(hour_string)
            )
            weather_code = _safe_int(_series_value(hourly, "weather_code", index))
            condition, emoji = _weather_condition_from_wmo(weather_code)
            hourly_forecast.append({
                "time": str(hour_string),
                "hour_label": hour_label,
                "weather_code": weather_code,
                "condition": condition,
                "emoji": emoji,
                "temperature": _safe_round(_series_value(hourly, "temperature_2m", index), 1),
                "humidity": _safe_int(_series_value(hourly, "relative_humidity_2m", index)),
                "precipitation": _safe_round(_series_value(hourly, "precipitation", index), 1),
                "precipitation_probability": _safe_int(
                    _series_value(hourly, "precipitation_probability", index)
                ),
                "wind_speed": _safe_round(_series_value(hourly, "wind_speed_10m", index), 1),
                "is_day": _safe_bool(_series_value(hourly, "is_day", index)),
            })

    chart_data = [
        {
            "day": day["day"][:3],
            "temp": day["temp_max"],
            "rainfall": day["precipitation_sum"],
        }
        for day in daily_forecast
    ]

    return {
        "daily": daily_forecast,
        "hourly": hourly_forecast,
        "chart_data": chart_data,
        "timezone": data.get("timezone") if isinstance(data.get("timezone"), str) else None,
        "timezone_abbreviation": (
            data.get("timezone_abbreviation")
            if isinstance(data.get("timezone_abbreviation"), str) else None
        ),
        "fetched_at": fetched_at,
    }


async def get_forecast(latitude: float, longitude: float) -> dict[str, Any]:
    """Cache provider data, but select the current local 24-hour window per call."""

    cache_key = f"forecast:{latitude:.4f}:{longitude:.4f}"
    params = {
        "latitude": str(latitude),
        "longitude": str(longitude),
        "daily": ",".join([
            "weather_code",
            "temperature_2m_max",
            "temperature_2m_min",
            "apparent_temperature_max",
            "apparent_temperature_min",
            "precipitation_sum",
            "precipitation_probability_max",
            "wind_speed_10m_max",
            "wind_direction_10m_dominant",
            "sunrise",
            "sunset",
        ]),
        "hourly": ",".join([
            "temperature_2m",
            "relative_humidity_2m",
            "precipitation_probability",
            "precipitation",
            "weather_code",
            "wind_speed_10m",
            "is_day",
        ]),
        "timezone": "auto",
        "forecast_days": "7",
    }

    async def fetch() -> tuple[dict[str, Any], str]:
        data = await _fetch_provider_json(
            FORECAST_URL, params, REQUEST_TIMEOUT_SECONDS, "Weather forecast"
        )
        _forecast_parts(data)
        return data, _utc_now().isoformat()

    cached_data, fetched_at = await _cached_fetch(
        cache_key, FORECAST_CACHE_TTL_SECONDS, fetch
    )
    return _build_forecast(cached_data, fetched_at, _utc_now())


def generate_agricultural_insights(
    current: dict[str, Any],
    forecast: dict[str, Any],
) -> list[dict[str, str]]:
    """Generate farmer-relevant insights only when observations support them."""

    insights: list[dict[str, str]] = []
    daily = forecast.get("daily", [])

    for day in daily[:2]:
        rain_probability = day.get("precipitation_probability")
        precipitation = day.get("precipitation_sum")
        if rain_probability is not None and rain_probability >= 60:
            amount = f"{precipitation:.1f} mm" if precipitation is not None else "amount unavailable"
            insights.append({
                "type": "rain_warning",
                "severity": "info",
                "message": (
                    f"Rain expected {day['day']} ({rain_probability}% probability, "
                    f"{amount}). Consider postponing irrigation."
                ),
            })
            break

    temperature = current.get("temperature")
    if temperature is not None and temperature >= 38:
        insights.append({
            "type": "heat_alert",
            "severity": "warning",
            "message": (
                f"High temperature alert: {temperature}°C. "
                "Ensure adequate irrigation and shade for heat-sensitive crops."
            ),
        })

    humidity = current.get("humidity")
    if humidity is not None and humidity <= 30:
        insights.append({
            "type": "low_humidity",
            "severity": "warning",
            "message": (
                f"Low humidity: {humidity}%. "
                "Crops may need more frequent irrigation to prevent water stress."
            ),
        })

    for day in daily[:3]:
        precipitation = day.get("precipitation_sum")
        if precipitation is not None and precipitation >= 50:
            insights.append({
                "type": "heavy_rain",
                "severity": "warning",
                "message": (
                    f"Heavy rainfall expected {day['day']}: {precipitation:.0f} mm. "
                    "Risk of waterlogging. Ensure proper drainage."
                ),
            })
            break

    wind_speed = current.get("wind_speed")
    if wind_speed is not None and wind_speed >= 40:
        insights.append({
            "type": "wind_warning",
            "severity": "warning",
            "message": (
                f"Strong winds: {wind_speed} km/h. "
                "Avoid spraying pesticides or fertilizers in windy conditions."
            ),
        })

    return insights
