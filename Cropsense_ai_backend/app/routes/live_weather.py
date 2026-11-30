"""
CropSense AI — Live Weather Routes
Provides endpoints for current weather, 7-day forecasts, geocoding, and agricultural insights.
Uses Open-Meteo API (no key required) with in-memory caching.
"""

import logging
from typing import Annotated

from fastapi import APIRouter, Query, HTTPException
from pydantic import BaseModel, Field

from app.services.live_weather_service import (
    WeatherServiceError,
    geocode_location,
    get_current_weather,
    get_forecast,
    generate_agricultural_insights,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/live-weather", tags=["Live Weather"])


class GeocodeResponse(BaseModel):
    success: bool = True
    latitude: float
    longitude: float
    display_name: str
    name: str


class CurrentWeatherResponse(BaseModel):
    success: bool = True
    location: str
    latitude: float
    longitude: float
    temperature: float
    feels_like: float | None
    humidity: int | None
    precipitation: float
    rain: float | None
    weather_code: int | None
    condition: str
    emoji: str
    cloud_cover: int | None
    wind_speed: float | None
    wind_direction: str
    wind_gusts: float | None
    is_day: bool | None
    sunrise: str | None
    sunset: str | None
    observation_time: str | None
    timezone: str | None
    timezone_abbreviation: str | None


class DayForecast(BaseModel):
    date: str
    day: str
    date_label: str
    weather_code: int | None
    condition: str
    emoji: str
    temp_max: float | None
    temp_min: float | None
    feels_max: float | None
    feels_min: float | None
    precipitation_sum: float | None
    precipitation_probability: int | None
    wind_speed_max: float | None
    wind_direction: str
    sunrise: str | None
    sunset: str | None


class HourForecast(BaseModel):
    time: str
    hour_label: str
    weather_code: int | None
    condition: str
    emoji: str
    temperature: float | None
    humidity: int | None
    precipitation: float | None
    precipitation_probability: int | None
    wind_speed: float | None
    is_day: bool | None


class ChartPoint(BaseModel):
    day: str
    temp: float | None
    rainfall: float | None


class ForecastResponse(BaseModel):
    success: bool = True
    daily: list[DayForecast]
    hourly: list[HourForecast]
    chart_data: list[ChartPoint]
    timezone: str | None
    timezone_abbreviation: str | None
    fetched_at: str


class InsightItem(BaseModel):
    type: str
    severity: str
    message: str


class InsightsResponse(BaseModel):
    success: bool = True
    insights: list[InsightItem]
    location: str
    latitude: float
    longitude: float


@router.get(
    "/geocode",
    response_model=GeocodeResponse,
    summary="Geocode a location name to coordinates",
    responses={
        400: {"description": "Location not found or invalid query"},
        503: {"description": "Geocoding service unavailable"},
    },
)
async def geocode(
    query: Annotated[str, Query(min_length=1, max_length=200, description="Location name, city, district, or PIN code")]
) -> GeocodeResponse:
    """Convert a location name or PIN code to latitude/longitude using Open-Meteo Geocoding API."""
    try:
        result = await geocode_location(query)
        return GeocodeResponse(**result)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except WeatherServiceError as exc:
        logger.warning("Geocoding provider failed for query '%s': %s", query, exc)
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        logger.error("Geocoding error for query '%s': %s", query, exc)
        raise HTTPException(
            status_code=503,
            detail="Geocoding service is temporarily unavailable. Please try again.",
        ) from exc


@router.get(
    "/current",
    response_model=CurrentWeatherResponse,
    summary="Get current weather for a location",
    responses={
        400: {"description": "Invalid coordinates"},
        503: {"description": "Weather service unavailable"},
    },
)
async def current_weather(
    latitude: Annotated[float, Query(ge=-90, le=90, description="Latitude")],
    longitude: Annotated[float, Query(ge=-180, le=180, description="Longitude")],
    location: Annotated[str, Query(min_length=1, max_length=200, description="Display location name")] = "Unknown",
) -> CurrentWeatherResponse:
    """Fetch current weather conditions from Open-Meteo forecast API."""
    try:
        weather = await get_current_weather(latitude, longitude)
        return CurrentWeatherResponse(location=location, latitude=latitude, longitude=longitude, **weather)
    except RuntimeError as exc:
        logger.warning("Current weather fetch failed for %.4f,%.4f: %s", latitude, longitude, exc)
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        logger.error("Unexpected error in current weather for %.4f,%.4f: %s", latitude, longitude, exc)
        raise HTTPException(
            status_code=503,
            detail="Weather data is temporarily unavailable. Please try again.",
        ) from exc


@router.get(
    "/forecast",
    response_model=ForecastResponse,
    summary="Get 7-day forecast and 24-hour hourly forecast",
    responses={
        400: {"description": "Invalid coordinates"},
        503: {"description": "Weather service unavailable"},
    },
)
async def forecast_weather(
    latitude: Annotated[float, Query(ge=-90, le=90, description="Latitude")],
    longitude: Annotated[float, Query(ge=-180, le=180, description="Longitude")],
) -> ForecastResponse:
    """Fetch 7-day daily + 24-hour hourly weather forecast from Open-Meteo."""
    try:
        forecast = await get_forecast(latitude, longitude)
        return ForecastResponse(**forecast)
    except RuntimeError as exc:
        logger.warning("Forecast fetch failed for %.4f,%.4f: %s", latitude, longitude, exc)
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        logger.error("Unexpected error in forecast for %.4f,%.4f: %s", latitude, longitude, exc)
        raise HTTPException(
            status_code=503,
            detail="Weather forecast is temporarily unavailable. Please try again.",
        ) from exc


@router.get(
    "/insights",
    response_model=InsightsResponse,
    summary="Get agricultural weather insights",
    responses={
        503: {"description": "Weather service unavailable"},
    },
)
async def weather_insights(
    latitude: Annotated[float, Query(ge=-90, le=90)],
    longitude: Annotated[float, Query(ge=-180, le=180)],
    location: Annotated[str, Query(min_length=1, max_length=200)] = "Unknown",
) -> InsightsResponse:
    """Generate farmer-relevant weather insights based on live data."""
    try:
        current = await get_current_weather(latitude, longitude)
        forecast = await get_forecast(latitude, longitude)
        insights = generate_agricultural_insights(current, forecast)
        return InsightsResponse(
            insights=[InsightItem(**i) for i in insights],
            location=location,
            latitude=latitude,
            longitude=longitude,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        logger.error("Unexpected error in weather insights: %s", exc)
        raise HTTPException(status_code=503, detail="Weather insights unavailable.") from exc
