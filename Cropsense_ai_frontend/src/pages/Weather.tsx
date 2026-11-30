import { useState, useEffect, useRef, useMemo, type FormEvent } from "react";
import {
  CloudSun,
  Droplets,
  Wind,
  MapPin,
  Search,
  Loader2,
  AlertCircle,
  RefreshCw,
  Eye,
  Navigation,
  Sunrise,
  Sunset,
  Sun,
  Cloud,
  CloudFog,
  CloudRain,
  CloudSnow,
  CloudLightning,
} from "lucide-react";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { useLanguage } from "../contexts/LanguageContext";
import type { Translations } from "../i18n/en";
import {
  translateWeatherCondition,
  translateWindDirection,
} from "../lib/weatherTranslation";
import {
  geocodeLocation,
  fetchCurrentWeather,
  fetchWeatherForecast,
  type CurrentWeather,
  type WeatherForecast,
} from "../lib/api/weatherApi";
import { Alert } from "../components/ui/Alert";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { PageHeader } from "../components/ui/PageHeader";

const DEFAULT_LOCATION = "Bangalore, Karnataka, India";
const DEFAULT_LAT = 12.9716;
const DEFAULT_LON = 77.5946;
const localeMap = { en: "en-IN", hi: "hi-IN", kn: "kn-IN", mr: "mr-IN" } as const;

function errorMessage(error: unknown, fallback: string): string {
  return error instanceof Error && error.message ? error.message : fallback;
}

function formatMetric(value: number | null, unit: string): string {
  return value === null ? "—" : `${value}${unit}`;
}

function WeatherGlyph({ code, className }: { code: number | null; className: string }) {
  let Icon = CloudSun;
  if (code === 0) Icon = Sun;
  else if (code === 3) Icon = Cloud;
  else if (code === 45 || code === 48) Icon = CloudFog;
  else if (code !== null && code >= 51 && code <= 67) Icon = CloudRain;
  else if (code !== null && code >= 71 && code <= 77) Icon = CloudSnow;
  else if (code !== null && code >= 80 && code <= 82) Icon = CloudRain;
  else if (code !== null && code >= 85 && code <= 86) Icon = CloudSnow;
  else if (code !== null && code >= 95) Icon = CloudLightning;
  return <Icon className={className} aria-hidden="true" />;
}

function formatCoordinates(
  latitude: number,
  longitude: number,
  t: Translations,
): string {
  const latDirection = latitude >= 0 ? t.coordinateNorth : t.coordinateSouth;
  const lonDirection = longitude >= 0 ? t.coordinateEast : t.coordinateWest;
  return `${Math.abs(latitude).toFixed(4)}°${latDirection}, ${Math.abs(longitude).toFixed(4)}°${lonDirection}`;
}

function formatDay(value: string, locale: string): string {
  const date = new Date(value.length === 10 ? `${value}T12:00:00` : value);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat(locale, {
    weekday: "short",
    day: "numeric",
    month: "short",
  }).format(date);
}

function formatHour(value: string, locale: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat(locale, { hour: "numeric" }).format(date);
}

function formatWallClock(value: string, locale: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value.split("T")[1]?.slice(0, 5) ?? value;
  return new Intl.DateTimeFormat(locale, { hour: "numeric", minute: "2-digit" }).format(date);
}

function formatObservationTime(
  value: string,
  locale: string,
  timezone: string | null,
): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  const hasExplicitZone = /(?:Z|[+-]\d{2}:\d{2})$/i.test(value);
  try {
    return new Intl.DateTimeFormat(locale, {
      hour: "numeric",
      minute: "2-digit",
      ...(hasExplicitZone && timezone ? { timeZone: timezone, timeZoneName: "short" as const } : {}),
    }).format(date);
  } catch {
    return new Intl.DateTimeFormat(locale, { hour: "numeric", minute: "2-digit" }).format(date);
  }
}

interface WeatherMetricProps {
  icon: typeof Droplets;
  label: string;
  value: string;
  tone: string;
}

function WeatherMetric({ icon: Icon, label, value, tone }: WeatherMetricProps) {
  return (
    <div className="flex items-center gap-3 rounded-xl border border-white/60 bg-white/70 px-3 py-3 backdrop-blur dark:border-surface-700 dark:bg-surface-900/60 sm:px-4">
      <Icon className={`h-5 w-5 shrink-0 ${tone}`} aria-hidden="true" />
      <div className="min-w-0">
        <p className="text-xs font-medium text-surface-500 dark:text-surface-400">{label}</p>
        <p className="mt-0.5 text-sm font-semibold text-surface-900 dark:text-surface-100">{value}</p>
      </div>
    </div>
  );
}

export default function Weather() {
  const { language, t } = useLanguage();
  const locale = localeMap[language];

  const [current, setCurrent] = useState<CurrentWeather | null>(null);
  const [forecast, setForecast] = useState<WeatherForecast | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [forecastError, setForecastError] = useState(false);
  const [locationName, setLocationName] = useState(DEFAULT_LOCATION);
  const [lat, setLat] = useState(DEFAULT_LAT);
  const [lon, setLon] = useState(DEFAULT_LON);

  const [searchQuery, setSearchQuery] = useState("");
  const [geoLoading, setGeoLoading] = useState(false);
  const [geoError, setGeoError] = useState<string | null>(null);
  const [locationDenied, setLocationDenied] = useState(false);

  const hasLoadedRef = useRef(false);
  const requestIdRef = useRef(0);

  async function loadWeather(latitude: number, longitude: number, loc: string) {
    const requestId = ++requestIdRef.current;
    setLoading(true);
    setError(null);
    setForecastError(false);

    const [currentResult, forecastResult] = await Promise.allSettled([
      fetchCurrentWeather(latitude, longitude, loc),
      fetchWeatherForecast(latitude, longitude),
    ]);

    if (requestId !== requestIdRef.current) return;

    if (currentResult.status === "fulfilled") {
      setCurrent(currentResult.value);
    } else {
      setCurrent(null);
      setError(errorMessage(currentResult.reason, t.weatherDataUnavailable));
    }

    if (forecastResult.status === "fulfilled") {
      setForecast(forecastResult.value);
    } else {
      setForecast(null);
      setForecastError(true);
    }

    setLoading(false);
  }

  useEffect(() => {
    if (hasLoadedRef.current) return;
    hasLoadedRef.current = true;
    if ("geolocation" in navigator) {
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          const nextLat = pos.coords.latitude;
          const nextLon = pos.coords.longitude;
          const loc = formatCoordinates(nextLat, nextLon, t);
          setLat(nextLat);
          setLon(nextLon);
          setLocationName(loc);
          void loadWeather(nextLat, nextLon, loc);
        },
        () => {
          setLocationDenied(true);
          setLocationName(DEFAULT_LOCATION);
          void loadWeather(DEFAULT_LAT, DEFAULT_LON, DEFAULT_LOCATION);
        },
        { timeout: 5000, maximumAge: 60000 },
      );
    } else {
      setLocationName(DEFAULT_LOCATION);
      void loadWeather(DEFAULT_LAT, DEFAULT_LON, DEFAULT_LOCATION);
    }
    // The initial location lookup must run only once.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function handleSearch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!searchQuery.trim() || geoLoading) return;
    setGeoLoading(true);
    setGeoError(null);
    try {
      const geo = await geocodeLocation(searchQuery.trim());
      setLat(geo.latitude);
      setLon(geo.longitude);
      setLocationName(geo.display_name);
      setSearchQuery("");
      setLocationDenied(false);
      await loadWeather(geo.latitude, geo.longitude, geo.display_name);
    } catch (err: unknown) {
      setGeoError(errorMessage(err, t.locationNotFound));
    } finally {
      setGeoLoading(false);
    }
  }

  function handleUseMyLocation() {
    if (!("geolocation" in navigator)) {
      setGeoError(t.geolocationNotSupported);
      return;
    }
    setGeoLoading(true);
    setGeoError(null);
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        const nextLat = pos.coords.latitude;
        const nextLon = pos.coords.longitude;
        const loc = formatCoordinates(nextLat, nextLon, t);
        setLat(nextLat);
        setLon(nextLon);
        setLocationName(loc);
        setLocationDenied(false);
        setGeoLoading(false);
        void loadWeather(nextLat, nextLon, loc);
      },
      (err) => {
        setGeoLoading(false);
        if (err.code === err.PERMISSION_DENIED) {
          setLocationDenied(true);
          setGeoError(t.locationPermissionDeniedManual);
        } else {
          setGeoError(t.locationRetrieveFailedManual);
        }
      },
      { timeout: 8000 },
    );
  }

  const isDefaultLocation = lat === DEFAULT_LAT && lon === DEFAULT_LON;
  const isCoordinateLocation = locationName.includes("°");
  const displayedLocation = isDefaultLocation
    ? t.defaultLocationFull || DEFAULT_LOCATION
    : isCoordinateLocation
      ? formatCoordinates(lat, lon, t)
      : locationName;

  const lastUpdated = current?.observation_time
    ? formatObservationTime(current.observation_time, locale, current.timezone)
    : null;

  const chartData = useMemo(
    () =>
      forecast?.chart_data.map((point, index) => ({
        ...point,
        day: formatDay(forecast.daily[index]?.date ?? point.day, locale),
      })) ?? [],
    [forecast, locale],
  );

  return (
    <div className="space-y-5 sm:space-y-6">
      <PageHeader
        eyebrow={t.weather}
        title={t.weatherTitle}
        description={t.weatherSubtitle}
        actions={
          <Button
            variant="secondary"
            onClick={() => void loadWeather(lat, lon, locationName)}
            loading={loading}
            leftIcon={<RefreshCw className="h-4 w-4" />}
          >
            {t.refreshWeather}
          </Button>
        }
      />

      <Card padding="md">
        <div className="mb-3 flex items-center gap-2">
          <MapPin className="h-4 w-4 text-primary-600 dark:text-primary-400" aria-hidden="true" />
          <h2 className="text-sm font-semibold text-surface-800 dark:text-surface-200">{t.changeLocation}</h2>
        </div>
        <form onSubmit={handleSearch} className="flex flex-col gap-2 sm:flex-row">
          <div className="relative min-w-0 flex-1">
            <label htmlFor="weather-location-search" className="sr-only">{t.searchLocationPlaceholder}</label>
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-surface-400" aria-hidden="true" />
            <input
              id="weather-location-search"
              type="search"
              value={searchQuery}
              onChange={(event) => setSearchQuery(event.target.value)}
              placeholder={t.searchLocationPlaceholder}
              className="min-h-11 w-full rounded-xl border border-surface-200 bg-surface-50 py-2.5 pl-10 pr-4 text-sm text-surface-900 placeholder:text-surface-400 outline-none transition focus:border-primary-500 focus-visible:ring-[3px] focus-visible:ring-primary-500/30 dark:border-surface-700 dark:bg-surface-900 dark:text-surface-100"
            />
          </div>
          <Button type="submit" loading={geoLoading} disabled={!searchQuery.trim()} leftIcon={<Search className="h-4 w-4" />}>
            {t.search}
          </Button>
          <Button
            type="button"
            variant="secondary"
            onClick={handleUseMyLocation}
            disabled={geoLoading}
            leftIcon={<Navigation className="h-4 w-4" />}
            aria-label={locationDenied ? `${t.myLocation}. ${t.locationDenied}` : t.myLocation}
          >
            {t.myLocation}
          </Button>
        </form>
        <p className="mt-3 flex items-center gap-1.5 text-xs text-surface-500 dark:text-surface-400">
          <MapPin className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
          <span>{displayedLocation}</span>
          {lastUpdated && <span>· {t.weatherObserved} {lastUpdated}</span>}
        </p>
        {geoError && (
          <Alert variant="danger" className="mt-3" onDismiss={() => setGeoError(null)}>
            {geoError}
          </Alert>
        )}
        {locationDenied && !geoError && (
          <p className="mt-2 text-xs text-surface-500 dark:text-surface-400">{t.locationDenied}</p>
        )}
        <span className="sr-only" role="status" aria-live="polite">
          {geoLoading ? t.loading : ""}
        </span>
      </Card>

      <Card
        padding="none"
        className="overflow-hidden border-0 bg-gradient-to-br from-amber-50 via-white to-blue-50 dark:from-surface-800 dark:via-surface-800 dark:to-surface-800"
      >
        <div className="p-5 sm:p-7" aria-live="polite" aria-busy={loading}>
          {loading ? (
            <div className="flex flex-col items-center justify-center gap-3 py-14" role="status">
              <Loader2 className="h-9 w-9 animate-spin text-primary-600" aria-hidden="true" />
              <p className="text-sm text-surface-600 dark:text-surface-400">{t.loading}</p>
            </div>
          ) : error ? (
            <div className="flex flex-col items-center py-10 text-center" role="alert">
              <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-danger-50 text-danger-600 dark:bg-danger-900/30 dark:text-danger-400">
                <AlertCircle className="h-7 w-7" aria-hidden="true" />
              </div>
              <h2 className="mt-4 text-lg font-semibold text-surface-900 dark:text-white">{t.weatherDataUnavailable}</h2>
              <p className="mt-2 max-w-md text-sm text-surface-600 dark:text-surface-400">{error}</p>
              <Button className="mt-5" variant="secondary" onClick={() => void loadWeather(lat, lon, locationName)} leftIcon={<RefreshCw className="h-4 w-4" />}>
                {t.tryAgain}
              </Button>
            </div>
          ) : current ? (
            <div className="grid gap-6 lg:grid-cols-[0.8fr_1.2fr] lg:items-center">
              <div className="flex items-center justify-center gap-5 text-center sm:justify-start sm:text-left">
                <div className="flex h-20 w-20 shrink-0 items-center justify-center rounded-3xl bg-amber-100/70 text-amber-600 dark:bg-amber-900/30 dark:text-amber-300">
                  <WeatherGlyph code={current.weather_code} className="h-11 w-11" />
                </div>
                <div>
                  <p className="text-5xl font-bold tracking-tight text-surface-900 dark:text-white">{current.temperature}°C</p>
                  <p className="mt-1 text-lg font-medium text-surface-700 dark:text-surface-200">
                    {translateWeatherCondition(current.condition, t)}
                  </p>
                  {current.feels_like !== null && (
                    <p className="mt-1 text-sm text-surface-500 dark:text-surface-400">{t.feelsLike} {current.feels_like}°C</p>
                  )}
                </div>
              </div>

              <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
                <WeatherMetric icon={Droplets} label={t.humidity} value={formatMetric(current.humidity, "%")} tone="text-blue-500" />
                <WeatherMetric icon={CloudRain} label={t.rainfall} value={formatMetric(current.precipitation, " mm")} tone="text-amber-500" />
                <WeatherMetric icon={Wind} label={t.wind} value={`${formatMetric(current.wind_speed, " km/h")} ${translateWindDirection(current.wind_direction, t)}`.trim()} tone="text-cyan-500" />
                <WeatherMetric icon={Eye} label={t.cloudCover} value={formatMetric(current.cloud_cover, "%")} tone="text-indigo-500" />
              </div>

              {(current.sunrise || current.sunset) && (
                <div className="flex flex-wrap items-center gap-4 border-t border-surface-200/70 pt-4 text-sm text-surface-600 dark:border-surface-700 dark:text-surface-400 lg:col-span-2">
                  {current.sunrise && (
                    <span className="inline-flex items-center gap-2">
                      <Sunrise className="h-4 w-4 text-amber-500" aria-hidden="true" />
                      {t.weatherSunrise}: {formatWallClock(current.sunrise, locale)}
                    </span>
                  )}
                  {current.sunset && (
                    <span className="inline-flex items-center gap-2">
                      <Sunset className="h-4 w-4 text-orange-500" aria-hidden="true" />
                      {t.weatherSunset}: {formatWallClock(current.sunset, locale)}
                    </span>
                  )}
                </div>
              )}
            </div>
          ) : null}
        </div>
      </Card>

      {!loading && !error && forecastError && (
        <Alert variant="danger">{t.weatherForecastUnavailable}</Alert>
      )}

      {!loading && !error && forecast && (
        <>
          <Card padding="md">
            <div className="mb-4 flex items-center justify-between gap-3">
              <h2 className="text-lg font-semibold text-surface-900 dark:text-surface-100">{t.sevenDayForecast}</h2>
              <CloudSun className="h-5 w-5 text-primary-600 dark:text-primary-400" aria-hidden="true" />
            </div>
            <ul className="grid grid-cols-2 gap-3 sm:grid-cols-4 lg:grid-cols-7">
              {forecast.daily.map((day) => (
                <li
                  key={day.date}
                  className="flex flex-col items-center rounded-xl border border-surface-100 bg-surface-50 px-3 py-4 text-center transition hover:-translate-y-0.5 hover:shadow-sm dark:border-surface-700 dark:bg-surface-900"
                >
                  <p className="text-xs font-medium text-surface-500 dark:text-surface-400">{formatDay(day.date, locale)}</p>
                  <WeatherGlyph code={day.weather_code} className="my-2 h-8 w-8 text-primary-600 dark:text-primary-300" />
                  <p className="text-xs font-medium text-surface-600 dark:text-surface-300">{translateWeatherCondition(day.condition, t)}</p>
                  <p className="mt-2 text-base font-bold text-surface-900 dark:text-white">{day.temp_max ?? "—"}°</p>
                  <p className="text-xs text-surface-500 dark:text-surface-400">{day.temp_min ?? "—"}°</p>
                  <p className="mt-2 text-xs text-blue-600 dark:text-blue-400">
                    {day.precipitation_sum === null ? "—" : `${day.precipitation_sum.toFixed(1)} mm`}
                  </p>
                  <p className="mt-1 text-xs text-surface-500 dark:text-surface-400">
                    {day.precipitation_probability === null ? "—" : `${day.precipitation_probability}%`}
                  </p>
                </li>
              ))}
            </ul>
          </Card>

          {forecast.hourly.length > 0 && (
            <Card padding="md">
              <h2 className="mb-4 text-lg font-semibold text-surface-900 dark:text-surface-100">{t.hourlyForecastTitle}</h2>
              <ul className="flex gap-3 overflow-x-auto pb-2" aria-label={t.hourlyForecastTitle}>
                {forecast.hourly.slice(0, 24).map((hour) => (
                  <li
                    key={hour.time}
                    className="flex min-w-[76px] flex-col items-center rounded-xl border border-surface-100 bg-surface-50 px-3 py-3 text-center dark:border-surface-700 dark:bg-surface-900"
                  >
                    <time dateTime={hour.time} className="whitespace-nowrap text-xs font-medium text-surface-500 dark:text-surface-400">
                      {formatHour(hour.time, locale)}
                    </time>
                    <WeatherGlyph code={hour.weather_code} className="my-2 h-6 w-6 text-primary-600 dark:text-primary-300" />
                    <span className="sr-only">{translateWeatherCondition(hour.condition, t)}</span>
                    <p className="text-sm font-bold text-surface-900 dark:text-white">{hour.temperature ?? "—"}°C</p>
                    <p className="mt-1 text-xs text-blue-600 dark:text-blue-400">
                      {hour.precipitation_probability === null ? "—" : `${hour.precipitation_probability}%`}
                    </p>
                  </li>
                ))}
              </ul>
            </Card>
          )}

          {chartData.length > 0 && (
            <Card padding="md">
              <h2 className="text-lg font-semibold text-surface-900 dark:text-surface-100">{t.temperatureAndRainfall}</h2>
              <p className="mt-1 text-sm text-surface-600 dark:text-surface-400">
                {t.weatherChartDescription.replace("{location}", displayedLocation)}
              </p>
              <div className="mt-5" role="img" aria-label={t.weatherChartDescription.replace("{location}", displayedLocation)}>
                <ResponsiveContainer width="100%" height={300}>
                  <AreaChart data={chartData} margin={{ top: 8, right: 8, left: -16, bottom: 0 }}>
                    <defs>
                      <linearGradient id="tempGrad" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#f59e0b" stopOpacity={0.25} />
                        <stop offset="95%" stopColor="#f59e0b" stopOpacity={0} />
                      </linearGradient>
                      <linearGradient id="rainGrad" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.2} />
                        <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--color-surface-200)" vertical={false} />
                    <XAxis dataKey="day" tick={{ fontSize: 11, fill: "var(--color-surface-500)" }} axisLine={false} tickLine={false} />
                    <YAxis yAxisId="temp" tick={{ fontSize: 11, fill: "var(--color-surface-500)" }} axisLine={false} tickLine={false} width={44} />
                    <YAxis yAxisId="rain" orientation="right" tick={{ fontSize: 11, fill: "var(--color-surface-500)" }} axisLine={false} tickLine={false} width={40} />
                    <Tooltip
                      contentStyle={{
                        borderRadius: "12px",
                        border: "1px solid var(--color-surface-200)",
                        background: "var(--color-surface-800)",
                        color: "var(--color-surface-100)",
                      }}
                      formatter={(value, name) => [`${value ?? "—"}${name === t.temperature ? " °C" : " mm"}`, name]}
                    />
                    <Legend />
                    <Area yAxisId="temp" type="monotone" dataKey="temp" name={t.temperature} stroke="#f59e0b" strokeWidth={2.5} fill="url(#tempGrad)" connectNulls />
                    <Area yAxisId="rain" type="monotone" dataKey="rainfall" name={t.rainfall} stroke="#3b82f6" strokeWidth={2.5} fill="url(#rainGrad)" connectNulls />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
              <table className="sr-only">
                <caption>{t.weatherChartDescription.replace("{location}", displayedLocation)}</caption>
                <thead>
                  <tr>
                    <th>{t.location}</th>
                    <th>{t.temperature} (°C)</th>
                    <th>{t.rainfall} (mm)</th>
                  </tr>
                </thead>
                <tbody>
                  {chartData.map((point) => (
                    <tr key={point.day}>
                      <td>{point.day}</td>
                      <td>{point.temp ?? "—"}</td>
                      <td>{point.rainfall ?? "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </Card>
          )}
        </>
      )}
    </div>
  );
}
