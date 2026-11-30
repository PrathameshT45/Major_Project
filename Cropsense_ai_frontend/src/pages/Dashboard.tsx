import { Link } from "react-router-dom";
import { useState, useEffect, useCallback, useRef } from "react";
import {
  CloudSun,
  ShieldCheck,
  Droplets,
  Wheat,
  Bot,
  CheckCircle2,
  CloudRain,
  ArrowRight,
  Loader2,
  AlertCircle,
  MapPin,
  Wind,
  Thermometer,
  Sunrise,
  Sunset,
} from "lucide-react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { translateCropName } from "../lib/cropNameTranslation.mjs";
import { translateWeatherCondition } from "../lib/weatherTranslation";
import { useLanguage } from "../contexts/LanguageContext";
import type { Translations } from "../i18n/en";
import { PageHeader } from "../components/ui/PageHeader";

function translateSeason(season: string | undefined | null, t: Translations): string {
  if (!season) return "";
  const s = season.trim().toLowerCase();
  switch (s) {
    case "kharif":
      return t.seasonKharif || season;
    case "rabi":
      return t.seasonRabi || season;
    case "zaid":
      return t.seasonZaid || season;
    case "summer":
      return t.seasonSummer || season;
    case "autumn":
      return t.seasonAutumn || season;
    case "winter":
      return t.seasonWinter || season;
    case "whole year":
      return t.seasonWholeYear || season;
    default:
      return season;
  }
}

function translateIrrigationLevel(level: "High" | "Medium" | "Low", t: Translations): string {
  switch (level) {
    case "High":
      return t.high;
    case "Medium":
      return t.medium;
    case "Low":
      return t.low;
    default:
      return level;
  }
}
import {
  fetchCurrentWeather,
  fetchWeatherForecast,
  fetchWeatherInsights,
  geocodeLocation,
  type CurrentWeather,
  type ChartPoint,
  type WeatherInsight,
} from "../lib/api/weatherApi";
import {
  fetchLatestDiseaseScan,
  getLatestDiseaseScan,
  subscribeToDiseaseHistory,
  type DiseaseHistoryRecord,
} from "../lib/diseaseHistory";
import {
  fetchLatestIrrigationScan,
  getLatestIrrigationScan,
  subscribeToIrrigationHistory,
  type IrrigationHistoryRecord,
} from "../lib/irrigationHistory";
import {
  fetchLatestCropRecommendation,
  getLatestCropRecommendation,
  subscribeToCropRecommendationHistory,
  type CropRecommendationRecord,
} from "../lib/cropRecommendationHistory";

const DEFAULT_LOCATION = "Bangalore";
const DEFAULT_LAT = 12.9716;
const DEFAULT_LON = 77.5946;

type HistoryKey = "disease" | "irrigation" | "crop";
type HistoryStatus = "loading" | "ready" | "error";

function formatCoordinate(value: number, positive: string, negative: string): string {
  return `${Math.abs(value).toFixed(2)}°${value >= 0 ? positive : negative}`;
}

function formatWeatherValue(value: number | null, unit: string): string {
  return value === null ? "—" : `${value}${unit}`;
}

const summaryCardClass =
  "flex h-full min-h-48 flex-col rounded-2xl border border-surface-100 bg-white p-5 shadow-sm dark:border-surface-700 dark:bg-surface-800";
const cardClass =
  "min-w-0 rounded-2xl border border-surface-100 bg-white p-5 shadow-sm dark:border-surface-700 dark:bg-surface-800 sm:p-6";
const iconTileClass =
  "shrink-0 rounded-xl bg-surface-100 p-2.5 dark:bg-surface-700";
const cardLinkClass =
  "inline-flex min-h-8 items-center gap-1.5 rounded-sm text-xs font-semibold text-primary-700 hover:text-primary-800 hover:underline dark:text-primary-400 dark:hover:text-primary-300";

function HistoryCardStatus({
  status,
  onRetry,
  t,
}: {
  status: HistoryStatus;
  onRetry: () => void;
  t: Translations;
}) {
  if (status === "ready") return null;

  if (status === "loading") {
    return (
      <div
        className="mt-4 flex min-h-24 items-center gap-2 text-sm text-surface-500 dark:text-surface-400"
        role="status"
        aria-live="polite"
      >
        <Loader2 className="h-4 w-4 animate-spin text-primary-500" aria-hidden="true" />
        <span>{t.loading}</span>
      </div>
    );
  }

  return (
    <div
      className="mt-4 flex min-h-24 flex-col items-start justify-center gap-2 rounded-xl bg-danger-50 p-3 text-danger-600 dark:bg-surface-700 dark:text-danger-400"
      role="alert"
    >
      <div className="flex items-center gap-2 text-sm font-medium">
        <AlertCircle className="h-4 w-4 shrink-0" aria-hidden="true" />
        <span>{t.apiErrorTitle}</span>
      </div>
      <button
        type="button"
        onClick={onRetry}
        className="min-h-8 rounded-md px-1 text-xs font-semibold underline underline-offset-2 hover:no-underline"
      >
        {t.tryAgain}
      </button>
    </div>
  );
}

export default function Dashboard() {
  const { t, language } = useLanguage();

  // Disease detection history state
  const [latestScan, setLatestScan] = useState<DiseaseHistoryRecord | null>(() =>
    getLatestDiseaseScan()
  );

  // Irrigation prediction history state
  const [latestIrrigation, setLatestIrrigation] = useState<IrrigationHistoryRecord | null>(() =>
    getLatestIrrigationScan()
  );

  // Crop recommendation history state
  const [latestCropRec, setLatestCropRec] = useState<CropRecommendationRecord | null>(() =>
    getLatestCropRecommendation()
  );
  const [historyStatus, setHistoryStatus] = useState<Record<HistoryKey, HistoryStatus>>(() => ({
    disease: latestScan ? "ready" : "loading",
    irrigation: latestIrrigation ? "ready" : "loading",
    crop: latestCropRec ? "ready" : "loading",
  }));

  const loadHistory = useCallback(async (
    key: HistoryKey,
    isActive: () => boolean = () => true,
  ) => {
    setHistoryStatus((current) => ({ ...current, [key]: "loading" }));

    try {
      switch (key) {
        case "disease": {
          const record = await fetchLatestDiseaseScan();
          if (isActive()) setLatestScan(record);
          break;
        }
        case "irrigation": {
          const record = await fetchLatestIrrigationScan();
          if (isActive()) setLatestIrrigation(record);
          break;
        }
        case "crop": {
          const record = await fetchLatestCropRecommendation();
          if (isActive()) setLatestCropRec(record);
          break;
        }
      }
      if (isActive()) {
        setHistoryStatus((current) => ({ ...current, [key]: "ready" }));
      }
    } catch {
      if (isActive()) {
        setHistoryStatus((current) => ({ ...current, [key]: "error" }));
      }
    }
  }, []);

  useEffect(() => {
    // Initial fetch from backend SQLite database with localStorage fallback
    let isMounted = true;
    const isActive = () => isMounted;
    void loadHistory("disease", isActive);
    void loadHistory("irrigation", isActive);
    void loadHistory("crop", isActive);

    // Keep all history states in sync with updates in this tab or other tabs
    const unsubscribeDisease = subscribeToDiseaseHistory((latest) => {
      if (!isMounted) return;
      setLatestScan(latest || getLatestDiseaseScan());
      setHistoryStatus((current) => ({ ...current, disease: "ready" }));
    });
    const unsubscribeIrrigation = subscribeToIrrigationHistory((latest) => {
      if (!isMounted) return;
      setLatestIrrigation(latest || getLatestIrrigationScan());
      setHistoryStatus((current) => ({ ...current, irrigation: "ready" }));
    });
    const unsubscribeCropRec = subscribeToCropRecommendationHistory((latest) => {
      if (!isMounted) return;
      setLatestCropRec(latest || getLatestCropRecommendation());
      setHistoryStatus((current) => ({ ...current, crop: "ready" }));
    });
    return () => {
      isMounted = false;
      unsubscribeDisease();
      unsubscribeIrrigation();
      unsubscribeCropRec();
    };
  }, [loadHistory]);

  // Weather state
  const [weather, setWeather] = useState<CurrentWeather | null>(null);
  const [chartData, setChartData] = useState<ChartPoint[]>([]);
  const [insights, setInsights] = useState<WeatherInsight[]>([]);
  const [locationName, setLocationName] = useState(DEFAULT_LOCATION);
  const [lat, setLat] = useState(DEFAULT_LAT);
  const [lon, setLon] = useState(DEFAULT_LON);
  const [weatherLoading, setWeatherLoading] = useState(true);
  const [weatherError, setWeatherError] = useState<string | null>(null);
  const [forecastError, setForecastError] = useState(false);
  const [insightsError, setInsightsError] = useState(false);
  const weatherRequestIdRef = useRef(0);

  const defaultCity = t.defaultLocationCity || DEFAULT_LOCATION;

  useEffect(() => {
    // Try browser geolocation first
    if ("geolocation" in navigator) {
      navigator.geolocation.getCurrentPosition(
        async (pos) => {
          const lat = pos.coords.latitude;
          const lon = pos.coords.longitude;
          setLat(lat);
          setLon(lon);
          try {
            const geo = await geocodeLocation(`${lat},${lon}`);
            const loc = geo.display_name || defaultCity;
            setLocationName(loc);
            loadWeather(lat, lon, loc);
          } catch {
            const fallbackLoc = `${formatCoordinate(lat, t.coordinateNorth, t.coordinateSouth)} ${formatCoordinate(lon, t.coordinateEast, t.coordinateWest)}`;
            setLocationName(fallbackLoc);
            loadWeather(lat, lon, fallbackLoc);
          }
        },
        () => {
          // Permission denied — use default
          setLocationName(defaultCity);
          loadWeather(DEFAULT_LAT, DEFAULT_LON, defaultCity);
        },
        { timeout: 5000 }
      );
    } else {
      setLocationName(defaultCity);
      loadWeather(DEFAULT_LAT, DEFAULT_LON, defaultCity);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function loadWeather(latitude: number, longitude: number, loc: string) {
    const requestId = ++weatherRequestIdRef.current;
    setWeatherLoading(true);
    setWeatherError(null);
    setForecastError(false);
    setInsightsError(false);

    const [currentResult, forecastResult, insightsResult] = await Promise.allSettled([
      fetchCurrentWeather(latitude, longitude, loc),
      fetchWeatherForecast(latitude, longitude),
      fetchWeatherInsights(latitude, longitude, loc),
    ]);

    if (requestId !== weatherRequestIdRef.current) return;

    if (currentResult.status === "fulfilled") {
      setWeather(currentResult.value);
    } else {
      setWeather(null);
      const err = currentResult.reason;
      setWeatherError(err instanceof Error ? err.message : t.weatherDataUnavailable);
    }

    if (forecastResult.status === "fulfilled") {
      setChartData(forecastResult.value.chart_data);
    } else {
      setChartData([]);
      setForecastError(true);
    }

    if (insightsResult.status === "fulfilled") {
      setInsights(insightsResult.value.insights);
    } else {
      setInsights([]);
      setInsightsError(true);
    }

    setWeatherLoading(false);
  }

  useEffect(() => {
    return () => {
      weatherRequestIdRef.current += 1;
    };
  }, []);

  // Greeting based on time
  const hour = new Date().getHours();
  const greeting =
    hour < 12
      ? t.greetingMorning
      : hour < 17
        ? t.greetingAfternoon
        : t.greetingEvening;

  return (
    <div className="space-y-6 sm:space-y-8">
      <PageHeader
        eyebrow={t.sectionMain}
        title={greeting}
        description={t.dashboardSubtitle}
      />

      {/* Summary Cards */}
      <div className="grid gap-4 sm:grid-cols-2 sm:gap-5 xl:grid-cols-4">
        {/* Weather Card */}
        <div className={summaryCardClass}>
          <div className="flex flex-1 items-start justify-between">
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-surface-500 dark:text-surface-400">{t.weatherLabel}</p>
              {weatherLoading ? (
                <div
                  className="mt-3 flex items-center gap-2 text-sm text-surface-500 dark:text-surface-400"
                  role="status"
                  aria-live="polite"
                >
                  <Loader2 className="h-4 w-4 animate-spin text-amber-500" aria-hidden="true" />
                  <span>{t.loading}</span>
                </div>
              ) : weatherError ? (
                <p className="mt-3 text-sm text-danger-600 dark:text-danger-400" role="alert">{t.weatherUnavailable}</p>
              ) : weather ? (
                <>
                  <p className="mt-1 text-xl font-bold text-surface-900 dark:text-surface-100">
                    {weather.temperature}°C
                  </p>
                  <p className="mt-0.5 text-sm text-surface-400">
                    {translateWeatherCondition(weather.condition, t)}
                  </p>
                  <p className="mt-0.5 text-xs text-surface-400">
                    {t.humidity}: {formatWeatherValue(weather.humidity, "%")}
                  </p>
                </>
              ) : null}
            </div>
            <div className={iconTileClass}>
              <CloudSun className="h-5 w-5 text-amber-600 dark:text-amber-400" aria-hidden="true" />
            </div>
          </div>
        </div>

        {/* Crop Health */}
        <div className={summaryCardClass}>
          <div className="flex flex-1 items-start justify-between">
            <div className="flex h-full min-w-0 flex-col pr-2">
              <div className="flex items-center justify-between">
                <p className="text-sm font-medium text-surface-500 dark:text-surface-400">{t.cropHealthLabel}</p>
                {latestScan && (
                  <span
                    className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-semibold ${
                      latestScan.isHealthy
                        ? "bg-emerald-50 text-emerald-700 dark:bg-emerald-950/40 dark:text-emerald-300"
                        : "bg-amber-50 text-amber-700 dark:bg-amber-950/40 dark:text-amber-300"
                    }`}
                  >
                    {latestScan.isHealthy ? t.healthy : t.affected}
                  </span>
                )}
              </div>

              {latestScan ? (
                <>
                  <p className="mt-1 text-lg font-bold text-surface-900 truncate dark:text-surface-100" title={latestScan.predicted_disease}>
                    {latestScan.predicted_disease}
                  </p>
                  <div className="mt-0.5 flex flex-wrap items-center gap-x-2 text-xs text-surface-400">
                    <span>
                      {t.confidence}: {(latestScan.confidence * 100).toFixed(1)}%
                    </span>
                    <span>•</span>
                    <span>{new Date(latestScan.timestamp).toLocaleDateString(language)}</span>
                  </div>
                  {latestScan.predicted_crop && (
                    <p className="mt-0.5 text-xs text-surface-500">
                      {t.crop}: {latestScan.predicted_crop}
                    </p>
                  )}
                  <div className="mt-auto flex items-center gap-3 pt-3">
                    <Link
                      to="/disease-detection#history"
                      className={cardLinkClass}
                    >
                      {t.viewScanHistory}
                      <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                    </Link>
                  </div>
                </>
              ) : (
                <>
                  <HistoryCardStatus
                    status={historyStatus.disease}
                    onRetry={() => void loadHistory("disease")}
                    t={t}
                  />
                  {historyStatus.disease === "ready" && (
                    <>
                      <p className="mt-1 text-base font-semibold text-surface-800 dark:text-surface-100">
                        {t.cropHealthNoScans}
                      </p>
                      <p className="mt-1 text-xs leading-relaxed text-surface-500 dark:text-surface-400">
                        {t.cropHealthNoScansHint}
                      </p>
                      <div className="mt-auto pt-3">
                        <Link to="/disease-detection" className={cardLinkClass}>
                          {t.cropHealthScanNow}
                          <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                        </Link>
                      </div>
                    </>
                  )}
                </>
              )}
            </div>
            <div className={iconTileClass}>
              <ShieldCheck className={`h-5 w-5 ${latestScan?.isHealthy ? "text-emerald-600 dark:text-emerald-400" : latestScan ? "text-amber-600 dark:text-amber-400" : "text-primary-600 dark:text-primary-400"}`} aria-hidden="true" />
            </div>
          </div>
        </div>

        {/* Irrigation */}
        <div className={summaryCardClass}>
          <div className="flex flex-1 items-start justify-between">
            <div className="flex h-full min-w-0 flex-col pr-2">
              <div className="flex items-center justify-between">
                <p className="text-sm font-medium text-surface-500 dark:text-surface-400">{t.irrigationLabel}</p>
                {latestIrrigation && (
                  <span className="inline-flex items-center rounded-full bg-blue-50 px-2 py-0.5 text-[11px] font-semibold text-blue-700 dark:bg-blue-950/40 dark:text-blue-300">
                    {t.irrigationRecommendationBadge}
                  </span>
                )}
              </div>

              {latestIrrigation ? (
                <>
                  <div className="mt-1 flex items-baseline gap-2">
                    <span
                      className={`text-lg font-bold ${
                        latestIrrigation.prediction === "High"
                          ? "text-blue-700"
                          : latestIrrigation.prediction === "Medium"
                            ? "text-cyan-700"
                            : "text-amber-700"
                      }`}
                    >
                      {translateIrrigationLevel(latestIrrigation.prediction, t)} {t.irrigationWaterRequirement}
                    </span>
                    {typeof latestIrrigation.probabilities?.[latestIrrigation.prediction] === "number" && (
                      <span className="text-xs text-surface-400">
                        ({(latestIrrigation.probabilities[latestIrrigation.prediction] * 100).toFixed(0)}% {t.confidenceAbbr})
                      </span>
                    )}
                  </div>

                  <div className="mt-1 space-y-0.5 text-xs text-surface-600 dark:text-surface-300">
                    {typeof latestIrrigation.soilMoisture === "number" && (
                      <p>
                        <span className="text-surface-400">{t.irrigationSoilMoisture}:</span>{" "}
                        <span className="font-medium text-surface-700 dark:text-surface-200">{latestIrrigation.soilMoisture}%</span>
                      </p>
                    )}
                    {latestIrrigation.crop && (
                      <p>
                        <span className="text-surface-400">{t.crop}:</span>{" "}
                        <span className="font-medium text-surface-700 dark:text-surface-200">{latestIrrigation.crop}</span>
                      </p>
                    )}
                    <p className="text-[11px] text-surface-400 pt-0.5">
                      {t.estimatedGuidePrefix}: {latestIrrigation.guidance.recommendedDuration} ({latestIrrigation.guidance.estimatedWaterQuantity})
                    </p>
                  </div>

                  <div className="mt-auto pt-3">
                    <Link to="/irrigation" className={cardLinkClass}>
                      {t.viewIrrigationDetails}
                      <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                    </Link>
                  </div>
                </>
              ) : (
                <>
                  <HistoryCardStatus
                    status={historyStatus.irrigation}
                    onRetry={() => void loadHistory("irrigation")}
                    t={t}
                  />
                  {historyStatus.irrigation === "ready" && (
                    <>
                      <p className="mt-1 text-base font-semibold text-surface-800 dark:text-surface-100">
                        {t.irrigationNoInputs}
                      </p>
                      <p className="mt-1 text-xs leading-relaxed text-surface-500 dark:text-surface-400">
                        {t.irrigationNoInputsHint}
                      </p>
                      <div className="mt-auto pt-3">
                        <Link to="/irrigation" className={cardLinkClass}>
                          {t.irrigationOpenTool}
                          <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                        </Link>
                      </div>
                    </>
                  )}
                </>
              )}
            </div>
            <div className={iconTileClass}>
              <Droplets className="h-5 w-5 text-blue-600 dark:text-blue-400" aria-hidden="true" />
            </div>
          </div>
        </div>

        {/* Recommended Crop */}
        <div className={summaryCardClass}>
          <div className="flex flex-1 items-start justify-between">
            <div className="flex h-full min-w-0 flex-col pr-2">
              <p className="text-sm font-medium text-surface-500 dark:text-surface-400">{t.recommendedCropLabel}</p>

              {latestCropRec ? (
                <>
                  <p className="mt-1 flex items-center gap-2 text-lg font-bold text-surface-900 truncate dark:text-surface-100" title={latestCropRec.predicted_crop}>
                    <Wheat className="h-5 w-5 shrink-0 text-emerald-600 dark:text-emerald-400" aria-hidden="true" />
                    <span className="truncate">{translateCropName(latestCropRec.predicted_crop, language)}</span>
                  </p>
                  <div className="mt-0.5 text-xs text-surface-400 space-y-0.5">
                    <p>
                      {latestCropRec.season && <span>{translateSeason(latestCropRec.season, t)} · </span>}
                      {latestCropRec.district}, {latestCropRec.state}
                    </p>
                    <p>{new Date(latestCropRec.timestamp).toLocaleDateString(language)}</p>
                  </div>
                  <div className="mt-auto pt-3">
                    <Link to="/crop-recommendation" className={cardLinkClass}>
                      {t.viewRecommendation}
                      <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                    </Link>
                  </div>
                </>
              ) : (
                <>
                  <HistoryCardStatus
                    status={historyStatus.crop}
                    onRetry={() => void loadHistory("crop")}
                    t={t}
                  />
                  {historyStatus.crop === "ready" && (
                    <>
                      <p className="mt-1 text-base font-semibold text-surface-800 dark:text-surface-100">
                        {t.cropRecNoHistory}
                      </p>
                      <p className="mt-1 text-xs leading-relaxed text-surface-500 dark:text-surface-400">
                        {t.cropRecNoHistoryHint}
                      </p>
                      <div className="mt-auto pt-3">
                        <Link to="/crop-recommendation" className={cardLinkClass}>
                          {t.cropRecOpenTool}
                          <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                        </Link>
                      </div>
                    </>
                  )}
                </>
              )}
            </div>
            <div className={iconTileClass}>
              <Wheat className="h-5 w-5 text-emerald-600 dark:text-emerald-400" aria-hidden="true" />
            </div>
          </div>
        </div>
      </div>

      {/* Middle Row: Weather Summary + Chart */}
      <div className="grid gap-5 lg:grid-cols-5">
        {/* Current Weather Card */}
        <div className={`${cardClass} lg:col-span-2`}>
          <div className="mb-5 flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-lg font-semibold text-surface-900 dark:text-surface-100">{t.weatherLabel}</h2>
            {weather && (
              <div className="flex min-w-0 items-center gap-1 text-xs text-surface-500 dark:text-surface-400">
                <MapPin className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                <span className="max-w-40 truncate sm:max-w-56">{weather.location}</span>
              </div>
            )}
          </div>

          {weatherLoading ? (
            <div
              className="flex min-h-56 flex-col items-center justify-center gap-3"
              role="status"
              aria-live="polite"
            >
              <Loader2 className="h-8 w-8 animate-spin text-amber-500" aria-hidden="true" />
              <p className="text-sm text-surface-500 dark:text-surface-400">{t.loading}</p>
            </div>
          ) : weatherError ? (
            <div
              className="flex min-h-56 flex-col items-center justify-center gap-3 text-center"
              role="alert"
            >
              <AlertCircle className="h-8 w-8 text-danger-500" aria-hidden="true" />
              <p className="text-sm text-danger-600 dark:text-danger-400">{t.weatherDataUnavailable}</p>
              <button
                type="button"
                onClick={() => loadWeather(lat, lon, locationName)}
                className="min-h-9 rounded-lg px-3 text-sm font-semibold text-primary-700 hover:bg-primary-50 hover:underline dark:text-primary-400 dark:hover:bg-primary-900/30"
              >
                {t.tryAgain}
              </button>
            </div>
          ) : weather ? (
            <div className="space-y-4">
              <div className="flex items-center gap-4">
                <span className="flex h-16 w-16 shrink-0 items-center justify-center rounded-2xl bg-amber-50 text-amber-600 dark:bg-amber-900/30 dark:text-amber-300">
                  <CloudSun className="h-9 w-9" aria-hidden="true" />
                </span>
                <div>
                  <p className="text-3xl font-bold text-surface-900 dark:text-surface-100">{weather.temperature}°C</p>
                  <p className="text-sm text-surface-500 dark:text-surface-400">
                    {translateWeatherCondition(weather.condition, t)}
                  </p>
                  {weather.feels_like != null && (
                    <p className="text-xs text-surface-400">{t.feelsLike} {weather.feels_like}°C</p>
                  )}
                </div>
              </div>
              <div className="grid grid-cols-2 gap-2">
                <div className="flex items-center gap-2 rounded-lg bg-surface-50 p-2.5 dark:bg-surface-700">
                  <Droplets className="h-4 w-4 text-blue-500" aria-hidden="true" />
                  <div>
                    <p className="text-xs text-surface-500 dark:text-surface-400">{t.humidity}</p>
                    <p className="text-sm font-semibold">{formatWeatherValue(weather.humidity, "%")}</p>
                  </div>
                </div>
                <div className="flex items-center gap-2 rounded-lg bg-surface-50 p-2.5 dark:bg-surface-700">
                  <Wind className="h-4 w-4 text-cyan-500" aria-hidden="true" />
                  <div>
                    <p className="text-xs text-surface-500 dark:text-surface-400">{t.wind}</p>
                    <p className="text-sm font-semibold">{formatWeatherValue(weather.wind_speed, " km/h")}</p>
                  </div>
                </div>
                <div className="flex items-center gap-2 rounded-lg bg-surface-50 p-2.5 dark:bg-surface-700">
                  <CloudRain className="h-4 w-4 text-indigo-500" aria-hidden="true" />
                  <div>
                    <p className="text-xs text-surface-500 dark:text-surface-400">{t.rainfall}</p>
                    <p className="text-sm font-semibold">{weather.precipitation} mm</p>
                  </div>
                </div>
                <div className="flex items-center gap-2 rounded-lg bg-surface-50 p-2.5 dark:bg-surface-700">
                  <Thermometer className="h-4 w-4 text-red-400" aria-hidden="true" />
                  <div>
                    <p className="text-xs text-surface-500 dark:text-surface-400">{t.cloudCover}</p>
                    <p className="text-sm font-semibold">{formatWeatherValue(weather.cloud_cover, "%")}</p>
                  </div>
                </div>
              </div>
              {weather.sunrise && weather.sunset && (
                <div className="flex justify-between text-xs text-surface-400 pt-1">
                  <span className="inline-flex items-center gap-1">
                    <Sunrise className="h-3.5 w-3.5 text-amber-500" aria-hidden="true" />
                    {weather.sunrise.split("T")[1]?.slice(0, 5)}
                  </span>
                  <span className="inline-flex items-center gap-1">
                    <Sunset className="h-3.5 w-3.5 text-orange-500" aria-hidden="true" />
                    {weather.sunset.split("T")[1]?.slice(0, 5)}
                  </span>
                </div>
              )}
              <Link
                to="/weather"
                className="inline-flex min-h-9 items-center gap-1.5 rounded-sm text-sm font-medium text-primary-700 hover:text-primary-800 hover:underline dark:text-primary-400 dark:hover:text-primary-300"
              >
                {t.viewFullForecast}
                <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </Link>
            </div>
          ) : null}
        </div>

        {/* Weather Forecast Chart */}
        <div className={`${cardClass} lg:col-span-3`}>
          <h2 className="mb-5 text-lg font-semibold text-surface-900 dark:text-surface-100">
            {t.weatherForecast}
          </h2>
          {weatherLoading ? (
            <div
              className="flex h-56 items-center justify-center"
              role="status"
              aria-live="polite"
              aria-label={t.loading}
            >
              <Loader2 className="h-6 w-6 animate-spin text-amber-500" aria-hidden="true" />
            </div>
          ) : weatherError || forecastError ? (
            <div
              className="flex h-56 flex-col items-center justify-center gap-2 text-center"
              role="alert"
            >
              <AlertCircle className="h-6 w-6 text-danger-400" aria-hidden="true" />
              <p className="text-sm text-surface-500 dark:text-surface-400">{t.weatherForecastUnavailable}</p>
            </div>
          ) : chartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={260}>
              <LineChart data={chartData} margin={{ top: 8, right: 8, left: -16, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--color-surface-200)" />
                <XAxis
                  dataKey="day"
                  tick={{ fontSize: 12, fill: "var(--color-surface-500)" }}
                  axisLine={false}
                  tickLine={false}
                />
                <YAxis
                  tick={{ fontSize: 12, fill: "var(--color-surface-500)" }}
                  axisLine={false}
                  tickLine={false}
                />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "var(--color-surface-50)",
                    color: "var(--color-surface-900)",
                    borderColor: "var(--color-surface-200)",
                    borderRadius: "12px",
                    boxShadow: "0 4px 6px -1px rgb(0 0 0 / 0.05)",
                  }}
                />
                <Legend />
                <Line
                  type="monotone"
                  dataKey="temp"
                  name={t.temperature}
                  stroke="#f59e0b"
                  strokeWidth={2.5}
                  dot={{ r: 4, fill: "#f59e0b" }}
                  activeDot={{ r: 6 }}
                  connectNulls
                />
                <Line
                  type="monotone"
                  dataKey="rainfall"
                  name={t.rainfall}
                  stroke="#3b82f6"
                  strokeWidth={2.5}
                  dot={{ r: 4, fill: "#3b82f6" }}
                  activeDot={{ r: 6 }}
                />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <div
              className="flex h-56 items-center justify-center text-surface-500 dark:text-surface-400"
              role="status"
            >
              <p className="text-sm">{t.noForecastAvailable}</p>
            </div>
          )}
        </div>
      </div>

      {/* Bottom Row: AI Assistant + Agricultural Insights */}
      <div className="grid gap-5 lg:grid-cols-2">
        {/* AI Assistant Card */}
        <div className="min-w-0 rounded-2xl border border-primary-100 bg-gradient-to-br from-primary-50 to-white p-5 shadow-sm dark:border-primary-900 dark:from-primary-900/30 dark:to-surface-800 sm:p-6">
          <div className="mb-5 flex items-center gap-3">
            <div className={iconTileClass}>
              <Bot className="h-5 w-5 text-primary-600 dark:text-primary-400" aria-hidden="true" />
            </div>
            <div className="min-w-0">
              <h2 className="text-lg font-semibold text-surface-900 dark:text-surface-100">
                {t.aiAssistant}
              </h2>
              <p className="mt-0.5 text-sm text-surface-500 dark:text-surface-400">{t.askQuestion}</p>
            </div>
          </div>
          <Link
            to="/assistant"
            className="inline-flex min-h-11 w-full items-center justify-center gap-2 rounded-xl bg-primary-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-primary-700 dark:hover:bg-primary-500 sm:w-auto"
          >
            <Bot className="h-4 w-4" aria-hidden="true" />
            {t.askCropSense}
          </Link>
        </div>

        {/* Agricultural Weather Insights */}
        <div className={cardClass}>
          <h2 className="mb-5 text-lg font-semibold text-surface-900 dark:text-surface-100">
            {t.recentInsights}
          </h2>
          {weatherLoading ? (
            <div
              className="flex items-center gap-2 py-4 text-surface-500 dark:text-surface-400"
              role="status"
              aria-live="polite"
            >
              <Loader2 className="h-4 w-4 animate-spin text-primary-500" aria-hidden="true" />
              <span className="text-sm">{t.loading}</span>
            </div>
          ) : insights.length > 0 ? (
            <ul className="space-y-3">
              {insights.map((item, i) => {
                const Icon =
                  item.type === "rain_warning" ? CloudRain :
                  item.type === "heat_alert" ? Thermometer :
                  item.type === "heavy_rain" ? CloudRain :
                  item.type === "wind_warning" ? Wind :
                  CheckCircle2;
                const color =
                  item.severity === "warning" ? "text-amber-500" :
                  item.severity === "info" ? "text-blue-500" :
                  "text-primary-500";
                return (
                  <li
                    key={i}
                    className="flex items-start gap-3 rounded-xl bg-surface-50 p-3.5 dark:bg-surface-700"
                  >
                    <Icon className={`mt-0.5 h-5 w-5 shrink-0 ${color}`} aria-hidden="true" />
                    <span className="text-sm text-surface-700 dark:text-surface-200">{item.message}</span>
                  </li>
                );
              })}
            </ul>
          ) : weatherError || insightsError ? (
            <div
              className="flex items-center gap-2 py-4 text-surface-500 dark:text-surface-400"
              role="alert"
            >
              <AlertCircle className="h-4 w-4 shrink-0" aria-hidden="true" />
              <span className="text-sm">{t.weatherInsightsUnavailable}</span>
            </div>
          ) : (
            <div
              className="flex items-center gap-2 py-4 text-surface-500 dark:text-surface-400"
              role="status"
            >
              <CheckCircle2 className="h-5 w-5 shrink-0 text-primary-500" aria-hidden="true" />
              <span className="text-sm">{t.noWeatherAlerts}</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
