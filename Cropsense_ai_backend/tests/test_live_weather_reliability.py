"""Offline reliability tests for live weather, geocoding, caching, and routes.

Run with the standard library (pytest is intentionally not required):
    python -m unittest discover -s tests -p "test_live_weather_reliability.py" -v
"""

from __future__ import annotations

import asyncio
import os
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import httpx
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.routes import live_weather as weather_routes
from app.services import live_weather_service as weather


def current_payload() -> dict:
    return {
        "timezone": "Asia/Kolkata",
        "timezone_abbreviation": "IST",
        "utc_offset_seconds": 19800,
        "current": {
            "time": "2026-01-02T11:15",
            "temperature_2m": 24.36,
            "apparent_temperature": 25.12,
            "relative_humidity_2m": 61,
            "precipitation": 0.24,
            "rain": 0.24,
            "weather_code": 61,
            "cloud_cover": 72,
            "wind_speed_10m": 11.26,
            "wind_direction_10m": 135,
            "wind_gusts_10m": 21.45,
            "is_day": 1,
        },
        "daily": {
            "sunrise": ["2026-01-02T06:49"],
            "sunset": ["2026-01-02T18:05"],
        },
    }


def forecast_payload(
    start_local: datetime,
    hours: int = 48,
    timezone_name: str = "Asia/Kolkata",
    offset_seconds: int = 19800,
) -> dict:
    location_timezone = timezone(timedelta(seconds=offset_seconds))
    times = [start_local + timedelta(hours=index) for index in range(hours)]
    daily_times = [(start_local + timedelta(days=index)).date().isoformat() for index in range(7)]
    return {
        "timezone": timezone_name,
        "timezone_abbreviation": "IST",
        "utc_offset_seconds": offset_seconds,
        "daily": {
            "time": daily_times,
            "weather_code": [1, 2, 61, 3, 0, 80, 95],
            "temperature_2m_max": [25.2, 26.1, 24.8, 25.5, 26.3, 25.9, 24.7],
            "temperature_2m_min": [14.2, 15.1, 14.8, 15.5, 16.3, 15.9, 14.7],
            "apparent_temperature_max": [24.2, 25.1, 23.8, 24.5, 25.3, 24.9, 23.7],
            "apparent_temperature_min": [13.2, 14.1, 13.8, 14.5, 15.3, 14.9, 13.7],
            "precipitation_sum": [0.0, 0.4, 12.6, 1.2, 0.0, 2.4, 8.1],
            "precipitation_probability_max": [5, 20, 80, 30, 5, 45, 70],
            "wind_speed_10m_max": [12.2, 13.2, 18.2, 11.2, 10.2, 14.2, 20.2],
            "wind_direction_10m_dominant": [90, 135, 180, 225, 270, 315, 0],
            "sunrise": [f"{day}T06:49" for day in daily_times],
            "sunset": [f"{day}T18:05" for day in daily_times],
        },
        "hourly": {
            "time": [value.isoformat(timespec="minutes") for value in times],
            "unixtime": [
                int(value.replace(tzinfo=location_timezone).timestamp())
                for value in times
            ],
            "temperature_2m": [20.0 + index % 5 for index in range(hours)],
            "relative_humidity_2m": [50 + index % 10 for index in range(hours)],
            "precipitation_probability": [index % 100 for index in range(hours)],
            "precipitation": [round(index * 0.1, 1) for index in range(hours)],
            "weather_code": [index % 4 for index in range(hours)],
            "wind_speed_10m": [8.0 + index % 6 for index in range(hours)],
            "is_day": [1 if 6 <= value.hour <= 18 else 0 for value in times],
        },
    }


def mock_async_http(handler):
    """Use httpx's real async client/context manager with an offline transport."""
    real_client = httpx.AsyncClient

    def factory(*args, **kwargs):
        kwargs["transport"] = httpx.MockTransport(handler)
        return real_client(*args, **kwargs)

    return patch.object(weather.httpx, "AsyncClient", side_effect=factory)


def json_handler(payload: dict, requests: list[httpx.Request] | None = None):
    def handler(request: httpx.Request) -> httpx.Response:
        if requests is not None:
            requests.append(request)
        return httpx.Response(200, json=payload)

    return handler


def india_location(
    name: str = "Bengaluru",
    admin1: str = "Karnataka",
    admin2: str = "Bengaluru Urban",
    latitude: float = 12.9716,
    longitude: float = 77.5946,
    country_code: str = "IN",
) -> dict:
    return {
        "name": name,
        "admin1": admin1,
        "admin2": admin2,
        "admin3": "Bengaluru",
        "country": "India" if country_code == "IN" else "Pakistan",
        "country_code": country_code,
        "latitude": latitude,
        "longitude": longitude,
    }


class CurrentAndForecastServiceTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        weather._clear_cache()

    async def test_current_weather_maps_successful_provider_data(self) -> None:
        requests: list[httpx.Request] = []
        with mock_async_http(json_handler(current_payload(), requests)):
            result = await weather.get_current_weather(12.9716, 77.5946)

        self.assertEqual(result["temperature"], 24.4)
        self.assertEqual(result["feels_like"], 25.1)
        self.assertEqual(result["humidity"], 61)
        self.assertEqual(result["precipitation"], 0.2)
        self.assertEqual(result["rain"], 0.2)
        self.assertEqual(result["condition"], "Slight Rain")
        self.assertEqual(result["wind_direction"], "SE")
        self.assertEqual(result["wind_gusts"], 21.4)
        self.assertIs(result["is_day"], True)
        self.assertEqual(result["sunrise"], "2026-01-02T06:49")
        self.assertEqual(requests[0].url.params["timezone"], "auto")

    async def test_missing_core_current_observations_are_unavailable(self) -> None:
        for field in ("temperature_2m", "precipitation"):
            with self.subTest(field=field):
                weather._clear_cache()
                payload = current_payload()
                del payload["current"][field]
                with mock_async_http(json_handler(payload)):
                    with self.assertRaisesRegex(weather.WeatherServiceError, field):
                        await weather.get_current_weather(12.9716, 77.5946)

        weather._clear_cache()
        payload = current_payload()
        del payload["current"]
        with mock_async_http(json_handler(payload)):
            with self.assertRaisesRegex(weather.WeatherServiceError, "current"):
                await weather.get_current_weather(12.9716, 77.5946)

    async def test_missing_current_code_and_optional_values_are_not_fabricated(self) -> None:
        payload = current_payload()
        for field in (
            "weather_code",
            "apparent_temperature",
            "relative_humidity_2m",
            "rain",
            "cloud_cover",
            "wind_speed_10m",
            "wind_direction_10m",
            "wind_gusts_10m",
            "is_day",
        ):
            del payload["current"][field]
        with mock_async_http(json_handler(payload)):
            result = await weather.get_current_weather(12.9716, 77.5946)

        self.assertIsNone(result["weather_code"])
        self.assertEqual(result["condition"], "Unavailable")
        self.assertEqual(result["emoji"], "🌡️")
        self.assertIsNone(result["feels_like"])
        self.assertIsNone(result["humidity"])
        self.assertIsNone(result["rain"])
        self.assertIsNone(result["cloud_cover"])
        self.assertIsNone(result["wind_speed"])
        self.assertIsNone(result["wind_gusts"])
        self.assertIsNone(result["is_day"])
        self.assertEqual(result["wind_direction"], "N/A")
        self.assertEqual(result["precipitation"], 0.2)

    async def test_forecast_starts_at_actual_1115_ist_hour(self) -> None:
        payload = forecast_payload(datetime(2026, 1, 2, 0, 0))
        fixed_now = datetime(2026, 1, 2, 5, 45, tzinfo=timezone.utc)
        with (
            mock_async_http(json_handler(payload)),
            patch.object(weather, "_utc_now", return_value=fixed_now),
        ):
            result = await weather.get_forecast(12.9716, 77.5946)

        self.assertEqual(len(result["hourly"]), 24)
        self.assertEqual(result["hourly"][0]["time"], "2026-01-02T11:00")
        self.assertEqual(result["hourly"][0]["hour_label"], "11 AM")
        self.assertEqual(result["hourly"][-1]["time"], "2026-01-03T10:00")
        self.assertEqual(result["fetched_at"], fixed_now.isoformat())

    async def test_cached_provider_data_reselects_hour_after_local_hour_boundary(self) -> None:
        payload = forecast_payload(datetime(2026, 1, 2, 0, 0))
        now = [datetime(2026, 1, 2, 5, 45, tzinfo=timezone.utc)]
        calls = 0

        def handler(request: httpx.Request) -> httpx.Response:
            nonlocal calls
            calls += 1
            return httpx.Response(200, json=payload)

        with (
            mock_async_http(handler),
            patch.object(weather, "_utc_now", side_effect=lambda: now[0]),
        ):
            first = await weather.get_forecast(12.9716, 77.5946)
            now[0] = datetime(2026, 1, 2, 6, 35, tzinfo=timezone.utc)
            second = await weather.get_forecast(12.9716, 77.5946)

        self.assertEqual(calls, 1)
        self.assertEqual(first["hourly"][0]["time"], "2026-01-02T11:00")
        self.assertEqual(second["hourly"][0]["time"], "2026-01-02T12:00")
        self.assertEqual(first["fetched_at"], second["fetched_at"])

    async def test_forecast_uses_negative_offset_locations_local_day(self) -> None:
        payload = forecast_payload(
            datetime(2026, 1, 1, 0, 0),
            timezone_name="America/Los_Angeles",
            offset_seconds=-8 * 3600,
        )
        # 02:15 UTC is still the previous farmer-local day (18:15).
        fixed_now = datetime(2026, 1, 2, 2, 15, tzinfo=timezone.utc)
        with (
            mock_async_http(json_handler(payload)),
            patch.object(weather, "_utc_now", return_value=fixed_now),
        ):
            result = await weather.get_forecast(34.0522, -118.2437)

        self.assertEqual(result["hourly"][0]["time"], "2026-01-01T18:00")
        self.assertEqual(result["hourly"][-1]["time"], "2026-01-02T17:00")

    async def test_forecast_falls_back_to_provider_utc_offset(self) -> None:
        payload = forecast_payload(
            datetime(2026, 1, 1, 0, 0),
            timezone_name="Not/A_Real_Zone",
            offset_seconds=-8 * 3600,
        )
        del payload["hourly"]["unixtime"]
        fixed_now = datetime(2026, 1, 2, 2, 15, tzinfo=timezone.utc)
        with (
            mock_async_http(json_handler(payload)),
            patch.object(weather, "_utc_now", return_value=fixed_now),
            self.assertLogs(weather.logger, level="WARNING"),
        ):
            result = await weather.get_forecast(34.0522, -118.2437)

        self.assertEqual(result["hourly"][0]["time"], "2026-01-01T18:00")

    async def test_forecast_missing_values_remain_null(self) -> None:
        payload = forecast_payload(datetime(2026, 1, 2, 0, 0))
        for container in (payload["daily"], payload["hourly"]):
            del container["weather_code"]
            del container["precipitation_sum" if container is payload["daily"] else "precipitation"]
        del payload["hourly"]["is_day"]
        fixed_now = datetime(2026, 1, 2, 5, 45, tzinfo=timezone.utc)
        with (
            mock_async_http(json_handler(payload)),
            patch.object(weather, "_utc_now", return_value=fixed_now),
        ):
            result = await weather.get_forecast(12.9716, 77.5946)

        self.assertIsNone(result["daily"][0]["weather_code"])
        self.assertEqual(result["daily"][0]["condition"], "Unavailable")
        self.assertIsNone(result["daily"][0]["precipitation_sum"])
        self.assertIsNone(result["chart_data"][0]["rainfall"])
        self.assertIsNone(result["hourly"][0]["weather_code"])
        self.assertIsNone(result["hourly"][0]["precipitation"])
        self.assertIsNone(result["hourly"][0]["is_day"])

    async def test_forecast_without_any_timestamps_is_unavailable(self) -> None:
        payload = forecast_payload(datetime(2026, 1, 2, 0, 0))
        payload["daily"]["time"] = []
        payload["hourly"]["time"] = []
        with mock_async_http(json_handler(payload)):
            with self.assertRaisesRegex(weather.WeatherServiceError, "forecast data"):
                await weather.get_forecast(12.9716, 77.5946)

    async def test_concurrent_calls_share_one_inflight_provider_request(self) -> None:
        calls = 0
        started = asyncio.Event()
        release = asyncio.Event()

        async def handler(request: httpx.Request) -> httpx.Response:
            nonlocal calls
            calls += 1
            started.set()
            await release.wait()
            return httpx.Response(200, json=current_payload())

        with mock_async_http(handler):
            first = asyncio.create_task(weather.get_current_weather(12.9716, 77.5946))
            await started.wait()
            second = asyncio.create_task(weather.get_current_weather(12.9716, 77.5946))
            await asyncio.sleep(0)
            self.assertEqual(calls, 1)
            release.set()
            results = await asyncio.gather(first, second)
            self.assertEqual(results[0]["temperature"], results[1]["temperature"])
            cached = await weather.get_current_weather(12.9716, 77.5946)
            self.assertEqual(cached["temperature"], 24.4)
            self.assertEqual(calls, 1)
        self.assertEqual(weather._inflight, {})

    def test_all_audited_wmo_codes_have_specific_mappings(self) -> None:
        expected = {
            56: "Light Freezing Drizzle",
            57: "Dense Freezing Drizzle",
            66: "Light Freezing Rain",
            67: "Heavy Freezing Rain",
            77: "Snow Grains",
            85: "Slight Snow Showers",
            86: "Heavy Snow Showers",
            97: "Thunderstorm with Hail",
        }
        for code, condition in expected.items():
            with self.subTest(code=code):
                self.assertEqual(weather._weather_condition_from_wmo(code)[0], condition)
        self.assertEqual(weather._weather_condition_from_wmo(None)[0], "Unavailable")


class GeocodingTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        weather._clear_cache()

    async def test_coordinate_queries_skip_name_geocoding(self) -> None:
        requests: list[httpx.Request] = []
        with mock_async_http(json_handler({}, requests)):
            result = await weather.geocode_location("15.88746790489038,74.51344483842702")
        self.assertEqual(requests, [])
        self.assertEqual(result["latitude"], 15.88746790489038)
        self.assertEqual(result["longitude"], 74.51344483842702)
        self.assertEqual(result["display_name"], "15.8875°N, 74.5134°E")

    async def test_coordinate_queries_accept_hemisphere_suffixes(self) -> None:
        with mock_async_http(json_handler({})):
            result = await weather.geocode_location("33.7489°S 151.2093°E")
        self.assertEqual(result["latitude"], -33.7489)
        self.assertEqual(result["longitude"], 151.2093)
        self.assertEqual(result["display_name"], "33.7489°S, 151.2093°E")

    async def test_out_of_range_coordinate_queries_are_rejected(self) -> None:
        for query in ("91,77", "12,181", "nan,77"):
            with self.subTest(query=query):
                with self.assertRaisesRegex(ValueError, "Coordinates"):
                    await weather.geocode_location(query)

    async def test_bangalore_bengaluru_and_pin_aliases_use_india_provider_filter(self) -> None:
        for query in ("Bangalore", "Bengaluru", "560001", "PIN 560001"):
            with self.subTest(query=query):
                weather._clear_cache()
                requests: list[httpx.Request] = []
                payload = {"results": [india_location(name="Bangalore")]}
                with mock_async_http(json_handler(payload, requests)):
                    result = await weather.geocode_location(query)
                self.assertEqual(requests[0].url.params["countryCode"], "IN")
                self.assertEqual(requests[0].url.params["name"], "Bengaluru")
                self.assertEqual(result["latitude"], 12.9716)
                self.assertEqual(result["longitude"], 77.5946)

    async def test_country_filter_and_scoring_reject_bangalore_pakistan(self) -> None:
        payload = {
            "results": [
                india_location(
                    name="Bangalore",
                    admin1="Sindh",
                    admin2="Karachi",
                    latitude=24.86,
                    longitude=67.0,
                    country_code="PK",
                ),
                india_location(name="Bangalore"),
            ]
        }
        with mock_async_http(json_handler(payload)):
            result = await weather.geocode_location("Bangalore")
        self.assertIn("Karnataka", result["display_name"])
        self.assertEqual(result["latitude"], 12.9716)

    async def test_exact_state_admin_match_wins_over_other_indian_result(self) -> None:
        payload = {
            "results": [
                india_location(
                    name="Salem",
                    admin1="Gujarat",
                    admin2="Salem District",
                    latitude=21.2,
                    longitude=72.7,
                ),
                india_location(
                    name="Salem",
                    admin1="Tamil Nadu",
                    admin2="Salem District",
                    latitude=11.6643,
                    longitude=78.1460,
                ),
            ]
        }
        with mock_async_http(json_handler(payload)):
            result = await weather.geocode_location("Salem, Tamil Nadu")
        self.assertEqual(result["latitude"], 11.6643)

    async def test_ambiguous_location_asks_for_state_instead_of_guessing(self) -> None:
        payload = {
            "results": [
                india_location(name="Salem", admin1="Gujarat", latitude=21.2, longitude=72.7),
                india_location(name="Salem", admin1="Tamil Nadu", latitude=11.6643, longitude=78.1460),
            ]
        }
        with mock_async_http(json_handler(payload)):
            with self.assertRaisesRegex(weather.LocationAmbiguousError, "state or district"):
                await weather.geocode_location("Salem")

    async def test_mismatched_state_is_not_silently_ignored(self) -> None:
        payload = {"results": [india_location(name="Bangalore")]}
        with mock_async_http(json_handler(payload)):
            with self.assertRaises(weather.LocationNotFoundError):
                await weather.geocode_location("Bangalore, Kerala")

    async def test_no_results_is_a_location_error_not_provider_failure(self) -> None:
        with mock_async_http(json_handler({"results": []})):
            with self.assertRaises(weather.LocationNotFoundError):
                await weather.geocode_location("No Such Place")

    async def test_malformed_geocoding_payload_is_provider_unavailable(self) -> None:
        with mock_async_http(json_handler({"results": "not-a-list"})):
            with self.assertRaises(weather.WeatherServiceError):
                await weather.geocode_location("Bengaluru")


class CacheAndProxyTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        weather._clear_cache()

    def test_cache_is_bounded_and_evicts_least_recently_used(self) -> None:
        with patch.object(weather.time, "monotonic", return_value=100.0):
            for index in range(weather.CACHE_MAX_ENTRIES + 20):
                weather._cache_set(f"key:{index}", index)
        self.assertEqual(len(weather._cache), weather.CACHE_MAX_ENTRIES)
        self.assertNotIn("key:0", weather._cache)
        self.assertIn(f"key:{weather.CACHE_MAX_ENTRIES + 19}", weather._cache)
        self.assertIsNone(weather._cache_get("key:1", weather.CACHE_TTL_SECONDS))

    def test_cache_get_honors_ttl(self) -> None:
        with patch.object(weather.time, "monotonic", return_value=100.0):
            weather._cache_set("ttl", "fresh")
        with patch.object(weather.time, "monotonic", return_value=105.0):
            self.assertEqual(weather._cache_get("ttl", 10), "fresh")
        with patch.object(weather.time, "monotonic", return_value=111.0):
            self.assertIsNone(weather._cache_get("ttl", 10))

    async def test_expired_cache_serves_recent_stale_data_after_provider_failure(self) -> None:
        with mock_async_http(json_handler(current_payload())):
            fresh = await weather.get_current_weather(12.9716, 77.5946)

        cache_key = "current:12.9716:77.5946"
        weather._cache[cache_key] = (
            fresh,
            weather.time.monotonic() - weather.CACHE_TTL_SECONDS - 60,
        )

        def timeout(request: httpx.Request) -> httpx.Response:
            raise httpx.ConnectTimeout("offline", request=request)

        with mock_async_http(timeout):
            stale = await weather.get_current_weather(12.9716, 77.5946)

        self.assertEqual(stale, fresh)

    async def test_cache_older_than_stale_limit_is_not_served(self) -> None:
        with mock_async_http(json_handler(current_payload())):
            fresh = await weather.get_current_weather(12.9716, 77.5946)

        cache_key = "current:12.9716:77.5946"
        weather._cache[cache_key] = (
            fresh,
            weather.time.monotonic() - weather.STALE_CACHE_MAX_AGE_SECONDS - 1,
        )

        def timeout(request: httpx.Request) -> httpx.Response:
            raise httpx.ConnectTimeout("offline", request=request)

        with mock_async_http(timeout):
            with self.assertRaises(weather.WeatherServiceError):
                await weather.get_current_weather(12.9716, 77.5946)

    async def test_ipv6_loopback_no_proxy_tokens_are_sanitized_safely(self) -> None:
        environment = {
            "NO_PROXY": "localhost,[::1],::1,.example.test",
            "no_proxy": "localhost,[::1],::1,.example.test",
            "HTTPS_PROXY": "http://proxy.example.test:8080",
            "SSL_CERT_FILE": "C:/certs/company-ca.pem",
        }
        with patch.dict(os.environ, environment, clear=False):
            weather.sanitize_proxy_environment()
            self.assertEqual(
                os.environ["NO_PROXY"],
                "localhost,::1,::1,.example.test",
            )
            self.assertEqual(os.environ["HTTPS_PROXY"], environment["HTTPS_PROXY"])
            self.assertEqual(os.environ["SSL_CERT_FILE"], environment["SSL_CERT_FILE"])
            # The sentinel path is only for the preservation assertion above.
            os.environ.pop("SSL_CERT_FILE", None)
            async with weather._new_async_client(1.0) as client:
                self.assertTrue(client.trust_env)

    async def test_proxy_invalid_url_maps_to_service_unavailable(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            raise httpx.InvalidURL("Invalid port: ':1]'")

        with mock_async_http(handler):
            with self.assertRaisesRegex(weather.WeatherServiceError, "network connection"):
                await weather.get_current_weather(12.9716, 77.5946)


class LiveWeatherRouteTests(unittest.TestCase):
    def setUp(self) -> None:
        weather._clear_cache()
        app = FastAPI()
        app.include_router(weather_routes.router)
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.client.close()

    def test_current_route_preserves_partial_contract_with_nulls(self) -> None:
        payload = current_payload()
        del payload["current"]["weather_code"]
        del payload["current"]["apparent_temperature"]
        with mock_async_http(json_handler(payload)):
            response = self.client.get(
                "/api/live-weather/current",
                params={"latitude": 12.9716, "longitude": 77.5946, "location": "Bengaluru"},
            )
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertIsNone(body["weather_code"])
        self.assertIsNone(body["feels_like"])
        self.assertEqual(body["condition"], "Unavailable")
        self.assertEqual(body["location"], "Bengaluru")
        self.assertIn("precipitation", body)

    def test_current_route_returns_503_for_missing_required_precipitation(self) -> None:
        payload = current_payload()
        del payload["current"]["precipitation"]
        with mock_async_http(json_handler(payload)):
            response = self.client.get(
                "/api/live-weather/current",
                params={"latitude": 12.9716, "longitude": 77.5946},
            )
        self.assertEqual(response.status_code, 503)
        self.assertIn("precipitation", response.json()["detail"])

    def test_forecast_route_accepts_null_weather_and_chart_values(self) -> None:
        payload = forecast_payload(datetime(2026, 1, 2, 0, 0))
        del payload["daily"]["weather_code"]
        del payload["daily"]["precipitation_sum"]
        del payload["hourly"]["weather_code"]
        fixed_now = datetime(2026, 1, 2, 5, 45, tzinfo=timezone.utc)
        with (
            mock_async_http(json_handler(payload)),
            patch.object(weather, "_utc_now", return_value=fixed_now),
        ):
            response = self.client.get(
                "/api/live-weather/forecast",
                params={"latitude": 12.9716, "longitude": 77.5946},
            )
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertEqual(len(body["hourly"]), 24)
        self.assertEqual(body["hourly"][0]["time"], "2026-01-02T11:00")
        self.assertIsNone(body["daily"][0]["weather_code"])
        self.assertIsNone(body["chart_data"][0]["rainfall"])

    def test_geocoding_provider_timeout_and_http_failures_are_503(self) -> None:
        def timeout(request: httpx.Request) -> httpx.Response:
            raise httpx.ReadTimeout("timed out", request=request)

        with mock_async_http(timeout):
            response = self.client.get("/api/live-weather/geocode", params={"query": "Bengaluru"})
        self.assertEqual(response.status_code, 503)
        self.assertIn("timed out", response.json()["detail"])

        for status in (429, 500):
            with self.subTest(status=status):
                weather._clear_cache()
                with mock_async_http(lambda request: httpx.Response(status)):
                    response = self.client.get(
                        "/api/live-weather/geocode", params={"query": "Bengaluru"}
                    )
                self.assertEqual(response.status_code, 503)
                self.assertIn(str(status), response.json()["detail"])

    def test_current_and_forecast_http_failures_are_503(self) -> None:
        for path in ("current", "forecast"):
            for status in (429, 500):
                with self.subTest(path=path, status=status):
                    weather._clear_cache()
                    with mock_async_http(lambda request: httpx.Response(status)):
                        response = self.client.get(
                            f"/api/live-weather/{path}",
                            params={"latitude": 12.9716, "longitude": 77.5946},
                        )
                    self.assertEqual(response.status_code, 503)
                    self.assertIn(str(status), response.json()["detail"])

    def test_current_and_forecast_timeouts_are_503(self) -> None:
        def timeout(request: httpx.Request) -> httpx.Response:
            raise httpx.ReadTimeout("timed out", request=request)

        for path in ("current", "forecast"):
            with self.subTest(path=path):
                weather._clear_cache()
                with mock_async_http(timeout):
                    response = self.client.get(
                        f"/api/live-weather/{path}",
                        params={"latitude": 12.9716, "longitude": 77.5946},
                    )
                self.assertEqual(response.status_code, 503)
                self.assertIn("timed out", response.json()["detail"])

    def test_geocoding_success_preserves_response_fields(self) -> None:
        payload = {"results": [india_location(name="Bangalore")]}
        with mock_async_http(json_handler(payload)):
            response = self.client.get(
                "/api/live-weather/geocode", params={"query": "560001"}
            )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(
            set(response.json()),
            {"success", "latitude", "longitude", "display_name", "name"},
        )
        self.assertEqual(response.json()["name"], "Bangalore")

    def test_geocoding_accepts_coordinates_without_provider_lookup(self) -> None:
        requests: list[httpx.Request] = []
        with mock_async_http(json_handler({}, requests)):
            response = self.client.get(
                "/api/live-weather/geocode",
                params={"query": "15.88746790489038,74.51344483842702"},
            )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(requests, [])
        self.assertEqual(response.json()["latitude"], 15.88746790489038)
        self.assertEqual(response.json()["longitude"], 74.51344483842702)
        self.assertEqual(response.json()["display_name"], "15.8875°N, 74.5134°E")

    def test_geocoding_not_found_remains_400(self) -> None:
        with mock_async_http(json_handler({"results": []})):
            response = self.client.get(
                "/api/live-weather/geocode", params={"query": "No Such Place"}
            )
        self.assertEqual(response.status_code, 400)

    def test_ambiguous_geocoding_remains_400(self) -> None:
        payload = {
            "results": [
                india_location(name="Salem", admin1="Gujarat", latitude=21.2, longitude=72.7),
                india_location(name="Salem", admin1="Tamil Nadu", latitude=11.6643, longitude=78.1460),
            ]
        }
        with mock_async_http(json_handler(payload)):
            response = self.client.get(
                "/api/live-weather/geocode", params={"query": "Salem"}
            )
        self.assertEqual(response.status_code, 400)
        self.assertIn("ambiguous", response.json()["detail"])

    def test_existing_coordinate_validation_is_preserved(self) -> None:
        response = self.client.get(
            "/api/live-weather/current",
            params={"latitude": 91, "longitude": 77.5946},
        )
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main(verbosity=2)
