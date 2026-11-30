import { useEffect, useState } from "react";
import { Loader2, Droplets, AlertCircle } from "lucide-react";
import { useLanguage } from "../contexts/LanguageContext";
import { PageHeader } from "../components/ui/PageHeader";
import { FormSection } from "../components/ui/FormSection";
import { translateCropName } from "../lib/cropNameTranslation.mjs";
import {
  predictIrrigation,
  predictIrrigationFromWeather,
  type IrrigationPredictionResponse,
} from "../lib/api/irrigationApi";
import {
  buildIrrigationRequest,
  buildIrrigationWeatherRequest,
  getIrrigationWeatherSummary,
} from "../lib/irrigationRequest.mjs";
import { lookupCropLocationOptions } from "../lib/api/cropApi";
import {
  getIrrigationGuidance,
  saveIrrigationPrediction,
} from "../lib/irrigationHistory";

type PageState = "form" | "loading" | "result" | "error";
type PredictionMode = "direct" | "weather";

const IRRIGATION_LEVELS = ["High", "Medium", "Low"] as const;

const pageHeaderClass =
  "[&_p:first-child]:text-surface-600 [.dark_&_h1]:text-surface-50 [.dark_&_p]:text-surface-300 [.dark_&_p:first-child]:text-primary-400";

export default function Irrigation() {
  const { t, language } = useLanguage();
  const [state, setState] = useState<PageState>("form");
  const [result, setResult] =
    useState<IrrigationPredictionResponse | null>(null);
  const [mode, setMode] = useState<PredictionMode>("direct");
  const [error, setError] = useState("");
  const [form, setForm] = useState({
    crop: "",
    soilType: "",
    growthStage: "",
    season: "",
    mulchingUsed: "",
    temperature: "",
    humidity: "",
    rainfall: "",
    sunlightHours: "",
    soilMoisture: "",
    windSpeed: "",
    state: "",
    district: "",
  });
  const [states, setStates] = useState<string[]>([]);
  const [districts, setDistricts] = useState<string[]>([]);
  const [locationsLoading, setLocationsLoading] = useState(false);
  const [locationsError, setLocationsError] = useState("");

  useEffect(() => {
    let active = true;
    setLocationsLoading(true);
    setLocationsError("");
    void lookupCropLocationOptions()
      .then((response) => {
        if (active) setStates(response.states);
      })
      .catch((locationError: unknown) => {
        if (active) {
          setLocationsError(
            locationError instanceof Error
              ? locationError.message
              : t.cropLocationOptionsFailed,
          );
        }
      })
      .finally(() => {
        if (active) setLocationsLoading(false);
      });
    return () => {
      active = false;
    };
  }, [t.cropLocationOptionsFailed]);

  useEffect(() => {
    if (!form.state) {
      setDistricts([]);
      return;
    }
    let active = true;
    setLocationsLoading(true);
    setLocationsError("");
    void lookupCropLocationOptions({ state_names: form.state })
      .then((response) => {
        if (active) setDistricts(response.districts);
      })
      .catch((locationError: unknown) => {
        if (active) {
          setDistricts([]);
          setLocationsError(
            locationError instanceof Error
              ? locationError.message
              : t.cropLocationOptionsFailed,
          );
        }
      })
      .finally(() => {
        if (active) setLocationsLoading(false);
      });
    return () => {
      active = false;
    };
  }, [form.state]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (state === "loading") return;
    setState("loading");
    setError("");
    try {
      const prediction =
        mode === "weather"
          ? await predictIrrigationFromWeather(
              buildIrrigationWeatherRequest(form),
            )
          : await predictIrrigation(buildIrrigationRequest(form));
      setResult(prediction);
      setState("result");

      // Save irrigation prediction to local history
      saveIrrigationPrediction({
        prediction: prediction.prediction,
        probabilities: prediction.probabilities,
        crop: form.crop,
        soilType: form.soilType,
        soilMoisture: form.soilMoisture ? parseFloat(form.soilMoisture) : undefined,
        mode,
        location:
          mode === "weather" && form.state && form.district
            ? { state: form.state, district: form.district }
            : undefined,
      });
    } catch (submitError: unknown) {
      setError(
        submitError instanceof Error
          ? submitError.message
          : t.apiErrorMessage,
      );
      setState("error");
    }
  };

  const inputClass =
    "w-full rounded-xl border border-surface-200 bg-surface-50 px-4 py-2.5 text-sm text-surface-900 placeholder:text-surface-400 transition-colors focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20 disabled:cursor-not-allowed disabled:opacity-60 dark:border-surface-700 dark:bg-surface-900 dark:text-surface-100 dark:placeholder:text-surface-500";
  const labelClass = "mb-1.5 block text-sm font-medium text-surface-700 dark:text-surface-300";
  const backButtonClass =
    "rounded-xl border border-surface-200 bg-surface-100 px-5 py-2.5 text-sm font-semibold text-surface-700 shadow-sm transition-colors hover:bg-surface-50 dark:border-surface-600 dark:bg-surface-800 dark:text-surface-100 dark:hover:bg-surface-700";

  if (state === "loading") {
    return (
      <div className="mx-auto w-full min-w-0 max-w-3xl">
        <PageHeader
          className={pageHeaderClass}
          eyebrow={t.irrigationLabel}
          title={t.irrigationTitle}
          description={t.irrigationSubtitle}
        />
        <div
          role="status"
          aria-live="polite"
          className="flex flex-col items-center justify-center rounded-2xl border border-surface-200 dark:border-surface-700 bg-surface-100 dark:bg-surface-800 p-12 text-center shadow-sm sm:p-16"
        >
          <Loader2 className="mb-4 h-10 w-10 animate-spin text-blue-500" />
          <p className="text-lg font-semibold text-surface-800 dark:text-surface-100">
            {t.checking}
          </p>
        </div>
      </div>
    );
  }

  if (state === "error") {
    return (
      <div className="mx-auto w-full min-w-0 max-w-3xl">
        <PageHeader
          className={pageHeaderClass}
          eyebrow={t.irrigationLabel}
          title={t.irrigationTitle}
          description={t.irrigationSubtitle}
        />
        <div className="w-full min-w-0 rounded-2xl border border-red-300 bg-surface-100 dark:bg-surface-800 p-4 sm:p-6">
          <div className="flex items-start gap-3">
            <AlertCircle className="mt-0.5 h-5 w-5 shrink-0 text-red-500" />
            <p className="min-w-0 break-words text-sm text-surface-800 dark:text-surface-100">
              {error}
            </p>
          </div>
        </div>
        <button
          type="button"
          onClick={() => setState("form")}
          className={`mt-6 ${backButtonClass}`}
        >
          {t.back}
        </button>
      </div>
    );
  }

  if (state === "result" && result) {
    const weatherSummary = result.weather
      ? getIrrigationWeatherSummary(result.weather)
      : null;
    const confidence = result.probabilities[result.prediction];
    const guidance = getIrrigationGuidance(result.prediction);
    const levelLabels = {
      High: t.high,
      Medium: t.medium,
      Low: t.low,
    };
    const soilLabels: Record<string, string> = {
      Clay: t.soilClay,
      Loamy: t.soilLoamy,
      Sandy: t.soilSandy,
      Silt: t.soilSilt,
    };
    const stageLabels: Record<string, string> = {
      Flowering: t.stageFlowering,
      Harvest: t.stageHarvest,
      Sowing: t.stageSowing,
      Vegetative: t.stageVegetative,
    };
    const isHigh = result.prediction === "High";
    const isMedium = result.prediction === "Medium";

    return (
      <div className="mx-auto w-full min-w-0 max-w-3xl">
        <PageHeader
          className={pageHeaderClass}
          eyebrow={t.irrigationLabel}
          title={t.irrigationTitle}
          description={t.irrigationSubtitle}
          actions={
            <button
              type="button"
              onClick={() => setState("form")}
              className={backButtonClass}
            >
              {t.back}
            </button>
          }
        />

        <section
          className={`rounded-2xl border-2 p-5 shadow-sm sm:p-8 ${
            isHigh
              ? "border-blue-300 bg-surface-100 dark:bg-surface-800"
              : isMedium
                ? "border-cyan-300 bg-surface-100 dark:bg-surface-800"
                : "border-amber-300 bg-surface-100 dark:bg-surface-800"
          }`}
        >
          <div className="flex items-start gap-4">
            <div
              className={`shrink-0 rounded-xl p-3 ${
                isHigh
                  ? "bg-blue-500/15 text-blue-600"
                  : isMedium
                    ? "bg-cyan-500/15 text-cyan-600"
                    : "bg-amber-500/15 text-amber-600"
              }`}
            >
              <Droplets className="h-7 w-7" />
            </div>
            <div className="min-w-0 flex-1">
              <p className="text-sm font-medium text-surface-600 dark:text-surface-300">
                {t.irrigationRecommendation}
              </p>
              <p className="mt-1 text-2xl font-bold text-surface-900 dark:text-surface-50 sm:text-3xl">
                {levelLabels[result.prediction]}
              </p>

              <div className="mt-5">
                <div className="flex items-center justify-between gap-3 text-sm">
                  <span className="font-medium text-surface-600 dark:text-surface-300">{t.confidence}</span>
                  <span className="font-semibold text-surface-800 dark:text-surface-100">
                    {(confidence * 100).toFixed(1)}%
                  </span>
                </div>
                <div
                  role="meter"
                  aria-label={t.confidence}
                  aria-valuemin={0}
                  aria-valuemax={100}
                  aria-valuenow={Number((confidence * 100).toFixed(1))}
                  className="mt-2 h-2 overflow-hidden rounded-full bg-surface-200 dark:bg-surface-700"
                >
                  <div
                    className="h-full rounded-full bg-primary-500"
                    style={{ width: `${confidence * 100}%` }}
                  />
                </div>
              </div>

              <dl className="mt-5 grid gap-3 sm:grid-cols-3">
                {IRRIGATION_LEVELS.map((level) => (
                  <div
                    key={level}
                    className="rounded-xl border border-surface-200 dark:border-surface-700 bg-surface-50 dark:bg-surface-900 p-3"
                  >
                    <dt className="text-xs text-surface-500 dark:text-surface-400">{levelLabels[level]}</dt>
                    <dd className="mt-1 text-sm font-semibold text-surface-800 dark:text-surface-100">
                      {(result.probabilities[level] * 100).toFixed(1)}%
                    </dd>
                  </div>
                ))}
              </dl>
            </div>
          </div>
        </section>

        <section
          aria-label={t.irrigationRecommendation}
          className="mt-6 rounded-2xl border border-surface-200 dark:border-surface-700 bg-surface-100 dark:bg-surface-800 p-5 shadow-sm sm:p-6"
        >
          <dl className="grid gap-5 sm:grid-cols-3">
            <div>
              <dt className="text-xs font-medium text-surface-500 dark:text-surface-400">
                {t.irrigationWaterRequirement}
              </dt>
              <dd className="mt-1 text-sm font-semibold text-surface-800 dark:text-surface-100">
                {levelLabels[result.prediction]}
              </dd>
            </div>
            <div>
              <dt className="text-xs font-medium text-surface-500 dark:text-surface-400">
                {t.irrigationDuration}
              </dt>
              <dd className="mt-1 text-sm font-semibold text-surface-800 dark:text-surface-100">
                {guidance.recommendedDuration}
              </dd>
            </div>
            <div>
              <dt className="text-xs font-medium text-surface-500 dark:text-surface-400">
                {t.irrigationWaterQuantity}
              </dt>
              <dd className="mt-1 text-sm font-semibold text-surface-800 dark:text-surface-100">
                {guidance.estimatedWaterQuantity}
              </dd>
            </div>
          </dl>
        </section>

        {result.weather && weatherSummary && (
          <section className="mt-6 rounded-2xl border border-sky-300 bg-surface-100 dark:bg-surface-800 p-5 sm:p-6">
            <h2 className="text-sm font-semibold text-surface-800 dark:text-surface-100">
              {t.weatherTitle}
            </h2>
            <p className="mt-1 break-words text-xs text-surface-500 dark:text-surface-400">
              {weatherSummary.source} · {weatherSummary.provider} ·{" "}
              {weatherSummary.date} · {weatherSummary.timezone}
            </p>
            <dl className="mt-4 grid gap-3 sm:grid-cols-2">
              <div className="flex justify-between gap-3 text-sm">
                <dt className="text-surface-600 dark:text-surface-300">{t.temperature}</dt>
                <dd className="font-medium text-surface-800 dark:text-surface-100">{weatherSummary.Temperature_C}</dd>
              </div>
              <div className="flex justify-between gap-3 text-sm">
                <dt className="text-surface-600 dark:text-surface-300">{t.humidity}</dt>
                <dd className="font-medium text-surface-800 dark:text-surface-100">{weatherSummary.Humidity}</dd>
              </div>
              <div className="flex justify-between gap-3 text-sm">
                <dt className="text-surface-600 dark:text-surface-300">{t.rainfall}</dt>
                <dd className="font-medium text-surface-800 dark:text-surface-100">{weatherSummary.Rainfall_mm}</dd>
              </div>
              <div className="flex justify-between gap-3 text-sm">
                <dt className="text-surface-600 dark:text-surface-300">{t.sunlightHours}</dt>
                <dd className="font-medium text-surface-800 dark:text-surface-100">{weatherSummary.Sunlight_Hours}</dd>
              </div>
              <div className="flex justify-between gap-3 text-sm">
                <dt className="text-surface-600 dark:text-surface-300">{t.windSpeedUnit}</dt>
                <dd className="font-medium text-surface-800 dark:text-surface-100">{weatherSummary.Wind_Speed_kmh}</dd>
              </div>
              <div className="flex justify-between gap-3 text-sm">
                <dt className="text-surface-600 dark:text-surface-300">{t.soilMoistureFarmer}</dt>
                <dd className="font-medium text-surface-800 dark:text-surface-100">
                  {form.soilMoisture} · {weatherSummary.Soil_Moisture}
                </dd>
              </div>
            </dl>
            <div
              role="note"
              className="mt-4 flex items-start gap-2 rounded-xl border border-amber-300 bg-surface-50 dark:bg-surface-900 p-3 text-xs leading-relaxed text-surface-700 dark:text-surface-200"
            >
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
              <p>{weatherSummary.warning}</p>
            </div>
          </section>
        )}

        <section
          aria-label={t.irrigationSubtitle}
          className="mt-6 rounded-2xl border border-surface-200 dark:border-surface-700 bg-surface-100 dark:bg-surface-800 p-5 shadow-sm sm:p-6"
        >
          <dl className="grid gap-x-5 gap-y-4 sm:grid-cols-2">
            <div>
              <dt className="text-xs text-surface-500 dark:text-surface-400">{t.crop}</dt>
              <dd className="mt-1 text-sm font-semibold text-surface-800 dark:text-surface-100">
                {translateCropName(form.crop, language)}
              </dd>
            </div>
            <div>
              <dt className="text-xs text-surface-500 dark:text-surface-400">{t.soilType}</dt>
              <dd className="mt-1 text-sm font-semibold text-surface-800 dark:text-surface-100">
                {soilLabels[form.soilType] ?? form.soilType}
              </dd>
            </div>
            <div>
              <dt className="text-xs text-surface-500 dark:text-surface-400">{t.growthStage}</dt>
              <dd className="mt-1 text-sm font-semibold text-surface-800 dark:text-surface-100">
                {stageLabels[form.growthStage] ?? form.growthStage}
              </dd>
            </div>
            <div>
              <dt className="text-xs text-surface-500 dark:text-surface-400">
                {t.directInput} / {t.weatherAssisted}
              </dt>
              <dd className="mt-1 text-sm font-semibold text-surface-800 dark:text-surface-100">
                {mode === "direct" ? t.directInput : t.weatherAssisted}
              </dd>
            </div>
            {mode === "weather" && (
              <div className="sm:col-span-2">
                <dt className="text-xs text-surface-500 dark:text-surface-400">{t.location}</dt>
                <dd className="mt-1 text-sm font-semibold text-surface-800 dark:text-surface-100">
                  {form.district}, {form.state}
                </dd>
              </div>
            )}
          </dl>
        </section>
      </div>
    );
  }

  return (
    <div className="mx-auto w-full min-w-0 max-w-3xl">
      <PageHeader
        className={pageHeaderClass}
        eyebrow={t.irrigationLabel}
        title={t.irrigationTitle}
        description={t.irrigationSubtitle}
      />

      <div
        role="group"
        aria-label={`${t.directInput} / ${t.weatherAssisted}`}
        className="mb-6 grid w-full min-w-0 grid-cols-2 gap-1 rounded-xl border border-surface-200 dark:border-surface-700 bg-surface-100 dark:bg-surface-800 p-1 shadow-sm"
      >
        <button
          type="button"
          aria-pressed={mode === "direct"}
          onClick={() => setMode("direct")}
          className={`min-w-0 rounded-lg px-2 py-2.5 text-sm font-semibold transition-colors sm:px-4 ${
            mode === "direct"
              ? "bg-primary-600 text-white shadow-sm"
              : "text-surface-600 dark:text-surface-300 hover:bg-surface-50 dark:hover:bg-surface-700"
          }`}
        >
          {t.directInput}
        </button>
        <button
          type="button"
          aria-pressed={mode === "weather"}
          onClick={() => setMode("weather")}
          className={`min-w-0 rounded-lg px-2 py-2.5 text-sm font-semibold transition-colors sm:px-4 ${
            mode === "weather"
              ? "bg-primary-600 text-white shadow-sm"
              : "text-surface-600 dark:text-surface-300 hover:bg-surface-50 dark:hover:bg-surface-700"
          }`}
        >
          {t.weatherAssisted}
        </button>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        <FormSection
          title={`${t.crop} · ${t.soilType}`}
          step={1}
        >
          <div className="grid gap-5 md:grid-cols-2">
            <div>
              <label className={labelClass} htmlFor="irrigation-crop">
                {t.crop}
              </label>
              <select
                id="irrigation-crop"
                value={form.crop}
                onChange={(e) =>
                  setForm((previous) => ({ ...previous, crop: e.target.value }))
                }
                className={inputClass}
                required
              >
                <option value="">{t.selectCrop}</option>
                <option value="Cotton">{translateCropName("Cotton", language)}</option>
                <option value="Maize">{translateCropName("Maize", language)}</option>
                <option value="Potato">{translateCropName("Potato", language)}</option>
                <option value="Rice">{translateCropName("Rice", language)}</option>
                <option value="Sugarcane">{translateCropName("Sugarcane", language)}</option>
                <option value="Wheat">{translateCropName("Wheat", language)}</option>
              </select>
            </div>
            <div>
              <label className={labelClass} htmlFor="irrigation-soil-type">
                {t.soilType}
              </label>
              <select
                id="irrigation-soil-type"
                value={form.soilType}
                onChange={(e) =>
                  setForm((previous) => ({ ...previous, soilType: e.target.value }))
                }
                className={inputClass}
                required
              >
                <option value="">{t.selectSoilType}</option>
                <option value="Clay">{t.soilClay}</option>
                <option value="Loamy">{t.soilLoamy}</option>
                <option value="Sandy">{t.soilSandy}</option>
                <option value="Silt">{t.soilSilt}</option>
              </select>
            </div>
            <div className="md:col-span-2">
              <label className={labelClass} htmlFor="irrigation-growth-stage">
                {t.growthStage}
              </label>
              <select
                id="irrigation-growth-stage"
                value={form.growthStage}
                onChange={(e) =>
                  setForm((previous) => ({
                    ...previous,
                    growthStage: e.target.value,
                  }))
                }
                className={inputClass}
                required
              >
                <option value="">{t.selectGrowthStage}</option>
                <option value="Flowering">{t.stageFlowering}</option>
                <option value="Harvest">{t.stageHarvest}</option>
                <option value="Sowing">{t.stageSowing}</option>
                <option value="Vegetative">{t.stageVegetative}</option>
              </select>
            </div>
          </div>
        </FormSection>

        <FormSection
          title={`${t.seasonName} · ${t.mulchingUsed}`}
          step={2}
        >
          <div className="grid gap-5 md:grid-cols-2">
            <div>
              <label className={labelClass} htmlFor="irrigation-season">
                {t.seasonName}
              </label>
              <select
                id="irrigation-season"
                value={form.season}
                onChange={(e) =>
                  setForm((previous) => ({ ...previous, season: e.target.value }))
                }
                className={inputClass}
                required
              >
                <option value="">{t.selectSeason}</option>
                <option value="Kharif">{t.seasonKharif}</option>
                <option value="Rabi">{t.seasonRabi}</option>
                <option value="Zaid">{t.seasonZaid}</option>
              </select>
            </div>
            <div>
              <label className={labelClass} htmlFor="irrigation-mulching">
                {t.mulchingUsed}
              </label>
              <select
                id="irrigation-mulching"
                value={form.mulchingUsed}
                onChange={(e) =>
                  setForm((previous) => ({
                    ...previous,
                    mulchingUsed: e.target.value,
                  }))
                }
                className={inputClass}
                required
              >
                <option value="">{t.selectMulching}</option>
                <option value="No">{t.no}</option>
                <option value="Yes">{t.yes}</option>
              </select>
            </div>
            <div className="md:col-span-2">
              <label className={labelClass} htmlFor="irrigation-soil-moisture">
                {t.soilMoistureFarmer}
              </label>
              <input
                id="irrigation-soil-moisture"
                type="number"
                step="any"
                value={form.soilMoisture}
                onChange={(e) =>
                  setForm((previous) => ({
                    ...previous,
                    soilMoisture: e.target.value,
                  }))
                }
                className={inputClass}
                placeholder={t.enterSoilMoisture}
                required
              />
            </div>
          </div>
        </FormSection>

        {mode === "direct" ? (
          <FormSection
            title={t.weatherTitle}
            step={3}
            >
            <div className="grid gap-5 md:grid-cols-2">
              <div>
                <label className={labelClass} htmlFor="irrigation-temperature">
                  {t.temperatureField}
                </label>
                <input
                  id="irrigation-temperature"
                  type="number"
                  step="any"
                  value={form.temperature}
                  onChange={(e) =>
                    setForm((previous) => ({
                      ...previous,
                      temperature: e.target.value,
                    }))
                  }
                  className={inputClass}
                  placeholder={t.enterTemperature}
                  required
                />
              </div>
              <div>
                <label className={labelClass} htmlFor="irrigation-humidity">
                  {t.humidityField}
                </label>
                <input
                  id="irrigation-humidity"
                  type="number"
                  step="any"
                  value={form.humidity}
                  onChange={(e) =>
                    setForm((previous) => ({ ...previous, humidity: e.target.value }))
                  }
                  className={inputClass}
                  placeholder={t.enterHumidity}
                  required
                />
              </div>
              <div>
                <label className={labelClass} htmlFor="irrigation-rainfall">
                  {t.rainfallField}
                </label>
                <input
                  id="irrigation-rainfall"
                  type="number"
                  step="any"
                  value={form.rainfall}
                  onChange={(e) =>
                    setForm((previous) => ({ ...previous, rainfall: e.target.value }))
                  }
                  className={inputClass}
                  placeholder={t.enterRainfall}
                  required
                />
              </div>
              <div>
                <label className={labelClass} htmlFor="irrigation-sunlight">
                  {t.sunlightHours}
                </label>
                <input
                  id="irrigation-sunlight"
                  type="number"
                  step="any"
                  value={form.sunlightHours}
                  onChange={(e) =>
                    setForm((previous) => ({
                      ...previous,
                      sunlightHours: e.target.value,
                    }))
                  }
                  className={inputClass}
                  placeholder={t.enterSunlightHours}
                  required
                />
              </div>
              <div className="md:col-span-2">
                <label className={labelClass} htmlFor="irrigation-wind">
                  {t.windSpeedUnit}
                </label>
                <input
                  id="irrigation-wind"
                  type="number"
                  step="any"
                  value={form.windSpeed}
                  onChange={(e) =>
                    setForm((previous) => ({ ...previous, windSpeed: e.target.value }))
                  }
                  className={inputClass}
                  placeholder={t.enterWindSpeed}
                  required
                />
              </div>
            </div>
          </FormSection>
        ) : (
          <FormSection
            title={t.location}
            description={t.weatherAssisted}
            step={3}
            >
            <div className="grid gap-5 md:grid-cols-2" aria-busy={locationsLoading}>
              <div>
                <label className={labelClass} htmlFor="irrigation-state">
                  {t.stateName}
                </label>
                <select
                  id="irrigation-state"
                  value={form.state}
                  onChange={(e) =>
                    setForm((previous) => ({
                      ...previous,
                      state: e.target.value,
                      district: "",
                    }))
                  }
                  className={inputClass}
                  required
                  disabled={locationsLoading}
                >
                  <option value="">{t.selectState}</option>
                  {states.map((stateName) => (
                    <option key={stateName} value={stateName}>
                      {stateName}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className={labelClass} htmlFor="irrigation-district">
                  {t.districtName}
                </label>
                <select
                  id="irrigation-district"
                  value={form.district}
                  onChange={(e) =>
                    setForm((previous) => ({ ...previous, district: e.target.value }))
                  }
                  className={inputClass}
                  required
                  disabled={!form.state || locationsLoading}
                >
                  <option value="">{t.selectDistrict}</option>
                  {districts.map((district) => (
                    <option key={district} value={district}>
                      {district}
                    </option>
                  ))}
                </select>
              </div>
            </div>
            {locationsLoading && (
              <p
                role="status"
                className="mt-3 flex items-center gap-2 text-xs text-surface-500 dark:text-surface-400"
              >
                <Loader2 className="h-3.5 w-3.5 animate-spin" />
                {t.loading}
              </p>
            )}
            {locationsError && (
              <p className="mt-3 text-xs text-surface-700 dark:text-surface-200" role="alert">
                {locationsError}
              </p>
            )}
          </FormSection>
        )}

        <div className="flex justify-end">
          <button
            type="submit"
            className="w-full rounded-xl bg-primary-600 px-8 py-3 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-primary-700 sm:w-auto"
          >
            {t.checkIrrigation}
          </button>
        </div>
      </form>
    </div>
  );
}
