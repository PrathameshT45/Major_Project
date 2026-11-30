"""Offline tests for farmer-local irrigation dates and non-blocking routes."""

from __future__ import annotations

import asyncio
import threading
import unittest
from contextlib import contextmanager
from datetime import date
from unittest.mock import MagicMock, patch

import httpx
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.routes import irrigation as irrigation_routes
from app.services import irrigation_weather_service as irrigation_weather


def daily_payload(local_date: str = "2026-01-02") -> dict:
    return {
        "timezone": "Asia/Kolkata",
        "daily_units": {
            "time": "iso8601",
            "temperature_2m_mean": "°C",
            "relative_humidity_2m_mean": "%",
            "precipitation_sum": "mm",
            "sunshine_duration": "s",
            "wind_speed_10m_mean": "km/h",
        },
        "daily": {
            "time": [local_date],
            "temperature_2m_mean": [25.2],
            "relative_humidity_2m_mean": [81],
            "precipitation_sum": [3.4],
            "sunshine_duration": [40852.12],
            "wind_speed_10m_mean": [11.3],
        },
    }


def provider_response(payload: dict, url: str = "https://api.open-meteo.com/v1/forecast"):
    return httpx.Response(200, json=payload, request=httpx.Request("GET", url))


def mapped_weather() -> dict:
    return {
        "Temperature_C": 25.2,
        "Humidity": 81.0,
        "Rainfall_mm": 3.4,
        "Sunlight_Hours": 11.3478,
        "Wind_Speed_kmh": 11.3,
        "measurement": {
            "date": "2026-01-02",
            "timezone": "Asia/Kolkata",
            "period": "one calendar day",
            "source": "Open-Meteo",
            "provider": "forecast",
            "not_mapped": ["Soil_Moisture"],
        },
    }


class IrrigationDailyWeatherTests(unittest.TestCase):
    def test_default_date_comes_from_provider_farmer_timezone(self) -> None:
        response = provider_response(daily_payload("2026-01-02"))
        with (
            patch.object(irrigation_weather.httpx, "get", return_value=response) as mocked,
            patch.object(irrigation_weather, "_utc_today", return_value=date(2026, 1, 1)),
        ):
            weather = irrigation_weather.get_daily_weather(12.9716, 77.5946, None)

        params = mocked.call_args.kwargs["params"]
        self.assertEqual(mocked.call_args.args[0], irrigation_weather.FORECAST_URL)
        self.assertEqual(params["timezone"], "auto")
        self.assertEqual(params["forecast_days"], 1)
        self.assertNotIn("start_date", params)
        self.assertNotIn("end_date", params)
        self.assertEqual(weather["measurement"]["date"], "2026-01-02")
        self.assertEqual(weather["measurement"]["timezone"], "Asia/Kolkata")
        self.assertEqual(weather["measurement"]["provider"], "forecast")

    def test_explicit_historical_date_keeps_utc_archive_window(self) -> None:
        response = provider_response(
            daily_payload("2026-01-01"),
            "https://archive-api.open-meteo.com/v1/archive",
        )
        with (
            patch.object(irrigation_weather.httpx, "get", return_value=response) as mocked,
            patch.object(irrigation_weather, "_utc_today", return_value=date(2026, 1, 2)),
        ):
            weather = irrigation_weather.get_daily_weather(
                12.9716, 77.5946, date(2026, 1, 1)
            )

        params = mocked.call_args.kwargs["params"]
        self.assertEqual(mocked.call_args.args[0], irrigation_weather.ARCHIVE_URL)
        self.assertEqual(params["timezone"], "UTC")
        self.assertEqual(params["start_date"], "2026-01-01")
        self.assertEqual(params["end_date"], "2026-01-01")
        self.assertEqual(weather["measurement"]["timezone"], "UTC")
        self.assertEqual(weather["measurement"]["provider"], "archive")

    def test_explicit_current_date_uses_forecast_provider(self) -> None:
        response = provider_response(daily_payload("2026-01-02"))
        with (
            patch.object(irrigation_weather.httpx, "get", return_value=response) as mocked,
            patch.object(irrigation_weather, "_utc_today", return_value=date(2026, 1, 2)),
        ):
            weather = irrigation_weather.get_daily_weather(
                12.9716, 77.5946, date(2026, 1, 2)
            )

        self.assertEqual(mocked.call_args.args[0], irrigation_weather.FORECAST_URL)
        self.assertEqual(weather["measurement"]["provider"], "forecast")

    def test_default_date_rejects_missing_provider_local_date(self) -> None:
        payload = daily_payload()
        payload["daily"]["time"] = []
        with patch.object(
            irrigation_weather.httpx,
            "get",
            return_value=provider_response(payload),
        ):
            with self.assertRaisesRegex(irrigation_weather.WeatherApiError, "local date"):
                irrigation_weather.get_daily_weather(12.9716, 77.5946, None)

    def test_default_date_rejects_missing_provider_timezone(self) -> None:
        payload = daily_payload()
        del payload["timezone"]
        with patch.object(
            irrigation_weather.httpx,
            "get",
            return_value=provider_response(payload),
        ):
            with self.assertRaisesRegex(irrigation_weather.WeatherApiError, "timezone"):
                irrigation_weather.get_daily_weather(12.9716, 77.5946, None)


class IrrigationRouteTests(unittest.TestCase):
    def setUp(self) -> None:
        app = FastAPI()
        app.include_router(irrigation_routes.router)
        self.client = TestClient(app)
        self.real_to_thread = asyncio.to_thread

    def tearDown(self) -> None:
        self.client.close()

    def test_weather_route_offloads_provider_and_passes_no_server_date(self) -> None:
        event_loop_threads: list[int] = []
        provider_threads: list[int] = []

        def provider(latitude, longitude, weather_date):
            provider_threads.append(threading.get_ident())
            self.assertIsNone(weather_date)
            return mapped_weather()

        async def recording_to_thread(function, *args):
            event_loop_threads.append(threading.get_ident())
            return await self.real_to_thread(function, *args)

        with (
            patch.object(irrigation_routes, "get_daily_weather", side_effect=provider) as provider_mock,
            patch.object(
                irrigation_routes.asyncio,
                "to_thread",
                side_effect=recording_to_thread,
            ) as offloaded,
        ):
            response = self.client.get(
                "/api/irrigation/weather",
                params={"latitude": 12.9716, "longitude": 77.5946},
            )

        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["weather"]["measurement"]["date"], "2026-01-02")
        offloaded.assert_awaited_once()
        self.assertEqual(offloaded.await_args.args[0], provider_mock)
        self.assertIsNone(offloaded.await_args.args[-1])
        self.assertNotEqual(provider_threads[0], event_loop_threads[0])

    def test_weather_route_preserves_explicit_date(self) -> None:
        with patch.object(
            irrigation_routes,
            "get_daily_weather",
            return_value=mapped_weather(),
        ) as provider:
            response = self.client.get(
                "/api/irrigation/weather",
                params={
                    "latitude": 12.9716,
                    "longitude": 77.5946,
                    "date": "2026-01-01",
                },
            )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(provider.call_args.args[2], date(2026, 1, 1))

    def test_predict_from_weather_uses_local_date_and_offloads_both_calls(self) -> None:
        payload = {
            "state": "Karnataka",
            "district": "Bengaluru Urban",
            "Soil_Moisture": 14.0,
            "Soil_Type": "Loamy",
            "Crop_Type": "Wheat",
            "Crop_Growth_Stage": "Vegetative",
            "Season": "Rabi",
            "Mulching_Used": "No",
        }

        @contextmanager
        def isolated_db():
            yield MagicMock()

        async def recording_to_thread(function, *args):
            return await self.real_to_thread(function, *args)

        with (
            patch.object(
                irrigation_routes.crop_location_service,
                "get_options",
                return_value=(["Karnataka"], ["Bengaluru Urban"], ["Rabi"]),
            ),
            patch.object(irrigation_routes, "geocode_district", return_value=(12.9716, 77.5946)) as geocode_mock,
            patch.object(irrigation_routes, "get_daily_weather", return_value=mapped_weather()) as daily,
            patch.object(
                irrigation_routes.irrigation_service,
                "predict",
                return_value=("Medium", {"High": 0.1, "Medium": 0.8, "Low": 0.1}),
            ),
            patch.object(irrigation_routes, "db_session", side_effect=isolated_db),
            patch.object(irrigation_routes, "save_irrigation_prediction"),
            patch.object(
                irrigation_routes.asyncio,
                "to_thread",
                side_effect=recording_to_thread,
            ) as offloaded,
        ):
            response = self.client.post("/api/irrigation/predict-from-weather", json=payload)

        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["prediction"], "Medium")
        self.assertEqual(offloaded.await_count, 2)
        self.assertEqual(offloaded.await_args_list[0].args[0], geocode_mock)
        self.assertIsNone(offloaded.await_args_list[1].args[-1])
        self.assertIsNone(daily.call_args.args[2])


if __name__ == "__main__":
    unittest.main(verbosity=2)
