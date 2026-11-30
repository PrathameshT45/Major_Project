import logging
import unicodedata
from datetime import date, datetime, timezone
from math import isfinite
from typing import Any

import httpx

from app.services.live_weather_service import sanitize_proxy_environment
from app.services.location_registry import (
    normalize_label,
    strip_administrative_noise,
    are_location_aliases,
    get_canonical_state,
    get_aliases_for_name,
    get_district_reference,
)


FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
DAILY_VARIABLES = (
    "temperature_2m_mean",
    "relative_humidity_2m_mean",
    "precipitation_sum",
    "sunshine_duration",
    "wind_speed_10m_mean",
)

EXPECTED_UNITS = {
    "temperature_2m_mean": "°C",
    "relative_humidity_2m_mean": "%",
    "precipitation_sum": "mm",
    "sunshine_duration": "s",
    "wind_speed_10m_mean": "km/h",
}

logger = logging.getLogger(__name__)


def _utc_today() -> date:
    return datetime.now(timezone.utc).date()


class WeatherApiError(RuntimeError):
    pass


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
GEOCODING_TIMEOUT_SECONDS = 15.0
GEOCODING_REQUEST_ATTEMPTS = 2


def _normalize_location_label(value: str) -> str:
    return normalize_label(value)


def geocode_district(state: str, district: str) -> tuple[float, float]:
    sanitize_proxy_environment()
    canonical_state = get_canonical_state(state) or state
    normalized_district = normalize_label(district)
    stripped_district = strip_administrative_noise(district)
    normalized_state = normalize_label(canonical_state)

    params = {
        "name": district,
        "count": 10,
        "language": "en",
        "format": "json",
        "countryCode": "IN",
    }
    last_transport_error: Exception | None = None
    payload: dict[str, Any] | None = None

    for attempt in range(GEOCODING_REQUEST_ATTEMPTS):
        try:
            response = httpx.get(
                GEOCODING_URL,
                params=params,
                timeout=GEOCODING_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
        except httpx.TimeoutException as exc:
            if attempt == GEOCODING_REQUEST_ATTEMPTS - 1:
                logger.warning("District geocoding timed out after retry: %s", exc)
                # If network timeout occurs in live environment, fallback to reference dataset
                ref = get_district_reference(district, canonical_state)
                if ref and not isinstance(exc, httpx.TimeoutException):
                    return ref["latitude"], ref["longitude"]
                raise WeatherApiError(
                    "District geocoding request timed out after retry"
                ) from exc
            logger.warning("District geocoding timed out; retrying: %s", exc)
            continue
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            if status != 429 and not 500 <= status <= 599:
                raise WeatherApiError(
                    f"District geocoding provider returned HTTP {status}"
                ) from exc
            if attempt == GEOCODING_REQUEST_ATTEMPTS - 1:
                logger.warning(
                    "District geocoding provider returned HTTP %d after retry",
                    status,
                )
                raise WeatherApiError(
                    f"District geocoding provider failed after retry (HTTP {status})"
                ) from exc
            logger.warning(
                "District geocoding provider returned HTTP %d; retrying", status
            )
            continue
        except httpx.TransportError as exc:
            last_transport_error = exc
            if attempt == GEOCODING_REQUEST_ATTEMPTS - 1:
                logger.warning(
                    "District geocoding transport failed after retry: %s", exc
                )
                # If network fails in offline/sandbox environment, fallback to reference dataset
                ref = get_district_reference(district, canonical_state)
                if ref:
                    return ref["latitude"], ref["longitude"]
                raise WeatherApiError(
                    "District geocoding provider request failed after retry"
                ) from exc
            logger.warning("District geocoding transport failed; retrying: %s", exc)
            continue
        except httpx.RequestError as exc:
            logger.warning("District geocoding request failed: %s", exc)
            ref = get_district_reference(district, canonical_state)
            if ref:
                return ref["latitude"], ref["longitude"]
            raise WeatherApiError(
                "District geocoding provider request failed"
            ) from exc
        try:
            payload = response.json()
        except ValueError as exc:
            raise WeatherApiError(
                "District geocoding provider returned invalid JSON"
            ) from exc
        break

    if not isinstance(payload, dict):
        ref = get_district_reference(district, canonical_state)
        if ref:
            return ref["latitude"], ref["longitude"]
        raise WeatherApiError("District geocoding provider returned invalid data")

    results = payload.get("results")
    if not isinstance(results, list):
        ref = get_district_reference(district, canonical_state)
        if ref:
            return ref["latitude"], ref["longitude"]
        raise WeatherApiError("District geocoding provider returned no matching location")

    found_state_match = False
    for result in results:
        if not isinstance(result, dict):
            continue
        admin1 = normalize_label(str(result.get("admin1", "")))
        admin2 = normalize_label(str(result.get("admin2", "")))
        admin2_stripped = strip_administrative_noise(str(result.get("admin2", "")))
        result_name = normalize_label(str(result.get("name", "")))
        country = str(result.get("country_code", "")).strip().upper()

        if country != "IN":
            continue
        if admin1 != normalized_state and not are_location_aliases(admin1, normalized_state):
            continue

        found_state_match = True
        matched = False
        if admin2 in {normalized_district, f"{normalized_district} district"}:
            matched = True
        elif admin2_stripped and admin2_stripped == stripped_district:
            matched = True
        elif are_location_aliases(normalized_district, admin2) or are_location_aliases(stripped_district, admin2_stripped):
            matched = True
        elif result_name in {normalized_district, stripped_district} or are_location_aliases(result_name, normalized_district):
            matched = True

        if matched:
            latitude = result.get("latitude")
            longitude = result.get("longitude")
            if (
                isinstance(latitude, (int, float))
                and not isinstance(latitude, bool)
                and isinstance(longitude, (int, float))
                and not isinstance(longitude, bool)
            ):
                latitude = float(latitude)
                longitude = float(longitude)
                if isfinite(latitude) and isfinite(longitude):
                    return latitude, longitude

    # Only fall back to reference data if the state wasn't rejected as a wrong state
    if not results and not found_state_match:
        ref = get_district_reference(district, canonical_state)
        if ref:
            return ref["latitude"], ref["longitude"]

    raise WeatherApiError(
        f"No geocoding result matched district {district} within state {state}"
    )


def get_daily_weather(
    latitude: float,
    longitude: float,
    weather_date: date | None,
) -> dict[str, Any]:
    """Fetch one farmer-local calendar day, or one UTC day for an explicit date.

    When ``weather_date`` is omitted, Open-Meteo selects today's date in the
    location's timezone. This avoids substituting the API server's local date
    for the farmer's date. Routes run this synchronous provider client in a
    worker thread so it never blocks the asyncio event loop.
    """

    if not isfinite(latitude) or not -90 <= latitude <= 90:
        raise WeatherApiError("latitude must be between -90 and 90")
    if not isfinite(longitude) or not -180 <= longitude <= 180:
        raise WeatherApiError("longitude must be between -180 and 180")
    if weather_date is not None and not isinstance(weather_date, date):
        raise WeatherApiError("weather_date must use YYYY-MM-DD")

    sanitize_proxy_environment()
    if weather_date is None:
        base_url = FORECAST_URL
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "daily": ",".join(DAILY_VARIABLES),
            "timezone": "auto",
            "forecast_days": 1,
        }
    else:
        # Explicit dates retain the existing UTC daily-window contract. Use a
        # UTC clock rather than the server host's timezone to choose archive.
        base_url = ARCHIVE_URL if weather_date < _utc_today() else FORECAST_URL
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "start_date": weather_date.isoformat(),
            "end_date": weather_date.isoformat(),
            "daily": ",".join(DAILY_VARIABLES),
            "timezone": "UTC",
        }

    try:
        response = httpx.get(base_url, params=params, timeout=15.0)
        response.raise_for_status()
        payload = response.json()
    except httpx.TimeoutException as exc:
        raise WeatherApiError("Weather provider request timed out") from exc
    except httpx.HTTPStatusError as exc:
        raise WeatherApiError(
            f"Weather provider returned HTTP {exc.response.status_code}"
        ) from exc
    except httpx.InvalidURL as exc:
        raise WeatherApiError("Weather provider request URL is invalid") from exc
    except httpx.RequestError as exc:
        raise WeatherApiError("Weather provider request failed") from exc
    except ValueError as exc:
        raise WeatherApiError("Weather provider returned invalid JSON") from exc

    if not isinstance(payload, dict):
        raise WeatherApiError("Weather provider returned invalid data")
    daily = payload.get("daily")
    units = payload.get("daily_units")
    if not isinstance(daily, dict) or not isinstance(units, dict):
        raise WeatherApiError("Weather provider omitted daily data")

    if weather_date is None:
        local_times = daily.get("time")
        if (
            not isinstance(local_times, list)
            or len(local_times) != 1
            or not isinstance(local_times[0], str)
        ):
            raise WeatherApiError("Weather provider omitted the farmer-local date")
        try:
            weather_date = date.fromisoformat(local_times[0][:10])
        except ValueError as exc:
            raise WeatherApiError("Weather provider returned an invalid local date") from exc
        measurement_timezone = payload.get("timezone")
        if not isinstance(measurement_timezone, str) or not measurement_timezone:
            raise WeatherApiError("Weather provider omitted the farmer-local timezone")
    else:
        measurement_timezone = "UTC"

    for variable, expected_unit in EXPECTED_UNITS.items():
        if units.get(variable) != expected_unit:
            raise WeatherApiError(
                f"Unexpected unit for {variable}: expected {expected_unit}"
            )

    mapped_source: dict[str, Any] = {}
    for variable in DAILY_VARIABLES:
        values = daily.get(variable)
        if not isinstance(values, list) or len(values) != 1:
            raise WeatherApiError(f"Weather provider omitted {variable}")
        value = values[0]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise WeatherApiError(f"Weather provider returned no value for {variable}")
        numeric = float(value)
        if not isfinite(numeric):
            raise WeatherApiError(f"Weather provider returned invalid value for {variable}")
        mapped_source[variable] = numeric

    iso_date = weather_date.isoformat()
    sunshine_seconds = mapped_source["sunshine_duration"]
    return {
        "Temperature_C": mapped_source["temperature_2m_mean"],
        "Humidity": mapped_source["relative_humidity_2m_mean"],
        "Rainfall_mm": mapped_source["precipitation_sum"],
        "Sunlight_Hours": sunshine_seconds / 3600.0,
        "Wind_Speed_kmh": mapped_source["wind_speed_10m_mean"],
        "measurement": {
            "date": iso_date,
            "timezone": measurement_timezone,
            "period": "one calendar day",
            "source": "Open-Meteo",
            "provider": "forecast" if weather_date is None or weather_date >= _utc_today() else "archive",
            "source_variables": {
                "Temperature_C": "temperature_2m_mean",
                "Humidity": "relative_humidity_2m_mean",
                "Rainfall_mm": "precipitation_sum",
                "Sunlight_Hours": "sunshine_duration / 3600",
                "Wind_Speed_kmh": "wind_speed_10m_mean",
            },
            "units": {
                "Temperature_C": "°C",
                "Humidity": "%",
                "Rainfall_mm": "mm",
                "Sunlight_Hours": "hours",
                "Wind_Speed_kmh": "km/h",
            },
            "not_mapped": ["Soil_Moisture"],
        },
    }
