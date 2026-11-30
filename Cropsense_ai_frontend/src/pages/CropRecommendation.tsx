import { useEffect, useState } from "react";
import {
  CheckCircle2,
  Loader2,
  CloudSun,
  Droplets,
  Wind,
  CloudRain,
  MapPin,
  AlertCircle,
} from "lucide-react";
import { useLanguage } from "../contexts/LanguageContext";
import { PageHeader } from "../components/ui/PageHeader";
import { FormSection } from "../components/ui/FormSection";
import {
  geocodeLocation,
  fetchCurrentWeather,
  type CurrentWeather,
} from "../lib/api/weatherApi";
import {
  translateWeatherCondition,
  translateWindDirection,
} from "../lib/weatherTranslation";
import { predictSoil, type SoilPredictResponse } from "../lib/api/soilApi";
import {
  lookupCropLocationOptions,
  lookupHistoricalArea,
  recommendCropFromHistoricalRecord,
  type HistoricalAreaRecord,
  type HistoricalCropRecordRecommendationResponse,
} from "../lib/api/cropApi";
import {
  buildHistoricalAreaDropdownOptions,
} from "../lib/historicalAreaSelection.mjs";
import {
  buildHistoricalCropRecordRequest,
  translateCropName,
} from "../lib/cropNameTranslation.mjs";
import { translateSeasonName } from "../lib/agriculturalTranslations";
import { saveCropRecommendation } from "../lib/cropRecommendationHistory";

type PageState = "form" | "loading" | "result" | "error";
type AreaState = "idle" | "loading" | "loaded" | "error";
type SoilPredictionState = "idle" | "loading" | "loaded" | "error";
const MAX_SOIL_IMAGE_SIZE = 10 * 1024 * 1024;

const pageHeaderClass =
  "[&_p:first-child]:text-surface-600 [.dark_&_h1]:text-surface-50 [.dark_&_p]:text-surface-300 [.dark_&_p:first-child]:text-primary-400";

function formatWeatherMetric(value: number | null, unit: string): string {
  return value === null ? "—" : `${value}${unit}`;
}

export default function CropRecommendation() {
  const { t, language } = useLanguage();
  const [pageState, setPageState] = useState<PageState>("form");
  const [states, setStates] = useState<string[]>([]);
  const [districts, setDistricts] = useState<string[]>([]);
  const [seasons, setSeasons] = useState<string[]>([]);
  const [statesLoading, setStatesLoading] = useState(true);
  const [districtsLoading, setDistrictsLoading] = useState(false);
  const [seasonsLoading, setSeasonsLoading] = useState(false);
  const [locationsError, setLocationsError] = useState("");
  const [records, setRecords] = useState<HistoricalAreaRecord[]>([]);
  const [areaState, setAreaState] = useState<AreaState>("idle");
  const [selectedRecordKey, setSelectedRecordKey] = useState("");
  const [selection, setSelection] = useState({
    state_names: "",
    district_names: "",
    season_names: "",
  });

  // Live weather state
  const [weather, setWeather] = useState<CurrentWeather | null>(null);
  const [resolvedLocationName, setResolvedLocationName] = useState("");
  const [weatherLoading, setWeatherLoading] = useState(false);
  const [weatherError, setWeatherError] = useState("");

  const [prediction, setPrediction] =
    useState<HistoricalCropRecordRecommendationResponse | null>(null);
  const [requestError, setRequestError] = useState("");
  const [soilImageUrl, setSoilImageUrl] = useState("");
  const [soilImageFile, setSoilImageFile] = useState<File | null>(null);
  const [soilPrediction, setSoilPrediction] =
    useState<SoilPredictResponse | null>(null);
  const [soilPredictionState, setSoilPredictionState] =
    useState<SoilPredictionState>("idle");
  const [soilImageError, setSoilImageError] = useState("");

  useEffect(() => {
    return () => {
      if (soilImageUrl) URL.revokeObjectURL(soilImageUrl);
    };
  }, [soilImageUrl]);

  useEffect(() => {
    let active = true;
    setStatesLoading(true);
    setLocationsError("");
    void lookupCropLocationOptions()
      .then((response) => {
        if (active) setStates(response.states);
      })
      .catch((error: unknown) => {
        if (active) {
          setLocationsError(
            error instanceof Error ? error.message : t.cropLocationOptionsFailed,
          );
        }
      })
      .finally(() => {
        if (active) setStatesLoading(false);
      });
    return () => {
      active = false;
    };
  }, [t.cropLocationOptionsFailed]);

  useEffect(() => {
    if (!selection.state_names) {
      setDistricts([]);
      setDistrictsLoading(false);
      return;
    }

    let active = true;
    setDistricts([]);
    setDistrictsLoading(true);
    setLocationsError("");
    void lookupCropLocationOptions({ state_names: selection.state_names })
      .then((response) => {
        if (active) setDistricts(response.districts);
      })
      .catch((error: unknown) => {
        if (active) {
          setLocationsError(
            error instanceof Error ? error.message : t.cropLocationOptionsFailed,
          );
        }
      })
      .finally(() => {
        if (active) setDistrictsLoading(false);
      });
    return () => {
      active = false;
    };
  }, [selection.state_names, t.cropLocationOptionsFailed]);

  useEffect(() => {
    if (!selection.state_names || !selection.district_names) {
      setSeasons([]);
      setSeasonsLoading(false);
      return;
    }

    let active = true;
    setSeasons([]);
    setSeasonsLoading(true);
    setLocationsError("");
    void lookupCropLocationOptions({
      state_names: selection.state_names,
      district_names: selection.district_names,
    })
      .then((response) => {
        if (active) setSeasons(response.seasons);
      })
      .catch((error: unknown) => {
        if (active) {
          setLocationsError(
            error instanceof Error ? error.message : t.cropLocationOptionsFailed,
          );
        }
      })
      .finally(() => {
        if (active) setSeasonsLoading(false);
      });
    return () => {
      active = false;
    };
  }, [
    selection.district_names,
    selection.state_names,
    t.cropLocationOptionsFailed,
  ]);

  useEffect(() => {
    if (
      !selection.state_names ||
      !selection.district_names ||
      !selection.season_names
    ) {
      setRecords([]);
      setAreaState("idle");
      return;
    }

    let active = true;
    setRecords([]);
    setSelectedRecordKey("");
    setAreaState("loading");
    void lookupHistoricalArea({
      state_names: selection.state_names,
      district_names: selection.district_names,
      season_names: selection.season_names,
    })
      .then((response) => {
        if (!active) return;
        setRecords(response.records);
        setAreaState("loaded");
      })
      .catch(() => {
        if (active) setAreaState("error");
      });
    return () => {
      active = false;
    };
  }, [
    selection.district_names,
    selection.season_names,
    selection.state_names,
  ]);

  // Fetch live weather when district and state are chosen
  useEffect(() => {
    if (!selection.district_names || !selection.state_names) {
      setWeather(null);
      setResolvedLocationName("");
      setWeatherLoading(false);
      setWeatherError("");
      return;
    }

    let active = true;
    setWeatherLoading(true);
    setWeatherError("");

    const locationQuery = `${selection.district_names}, ${selection.state_names}, India`;
    void geocodeLocation(locationQuery)
      .then((geo) => {
        if (!active) return null;
        setResolvedLocationName(geo.display_name || `${geo.name}, ${selection.state_names}`);
        return fetchCurrentWeather(
          geo.latitude,
          geo.longitude,
          geo.display_name || `${selection.district_names}, ${selection.state_names}`,
        );
      })
      .then((weatherData) => {
        if (!active || !weatherData) return;
        setWeather(weatherData);
      })
      .catch((err: unknown) => {
        if (!active) return;
        setWeather(null);
        setResolvedLocationName("");
        setWeatherError(
          err instanceof Error ? err.message : t.cropWeatherUnavailable,
        );
      })
      .finally(() => {
        if (active) setWeatherLoading(false);
      });

    return () => {
      active = false;
    };
  }, [selection.district_names, selection.state_names, t.cropWeatherUnavailable]);

  const areaOptions = buildHistoricalAreaDropdownOptions(
    records,
    selection.season_names,
  );
  const selectedOption =
    areaOptions.find((option) => option.value === selectedRecordKey) ?? null;
  const selectedRecord = selectedOption?.record ?? null;
  const canSubmit = Boolean(
    selectedOption?.selectable &&
      selectedRecord?.soil_for_crop &&
      selectedRecord.npk_source,
  );
  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!selectedRecord || !canSubmit || pageState === "loading") return;
    const soil = selectedRecord.soil_for_crop;
    if (!soil) return;

    setPageState("loading");
    setRequestError("");
    try {
      const response = await recommendCropFromHistoricalRecord(
        buildHistoricalCropRecordRequest({
          ...selectedRecord,
          soil_for_crop: soil,
        }),
      );
      setPrediction(response);
      setPageState("result");
      // Save successful prediction to local history
      saveCropRecommendation({
        predicted_crop: response.predicted_crop,
        reference_crop: response.reference_crop,
        npk_source: response.npk_source,
        matching_records: response.matching_records,
        model_inputs: response.model_inputs,
      });
    } catch (error: unknown) {
      setRequestError(
        error instanceof Error ? error.message : t.apiErrorMessage,
      );
      setPageState("error");
    }
  };

  const handleSoilImageChange = (file: File | undefined) => {
    setSoilImageError("");
    setSoilPrediction(null);
    setSoilPredictionState("idle");
    setSoilImageFile(null);
    if (soilImageUrl) setSoilImageUrl("");
    if (!file) return;
    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      setSoilImageError(t.invalidSoilImage);
      return;
    }
    if (file.size > MAX_SOIL_IMAGE_SIZE) {
      setSoilImageError(t.soilImageTooLarge);
      return;
    }
    setSoilImageFile(file);
    setSoilImageUrl(URL.createObjectURL(file));
  };

  const handleSoilImagePrediction = async () => {
    if (!soilImageFile || soilPredictionState === "loading") return;
    setSoilPredictionState("loading");
    setSoilImageError("");
    try {
      setSoilPrediction(await predictSoil(soilImageFile));
      setSoilPredictionState("loaded");
    } catch (error: unknown) {
      setSoilPredictionState("error");
      setSoilImageError(
        error instanceof Error ? error.message : t.soilBackendError,
      );
    }
  };

  const inputClass =
    "w-full rounded-xl border border-surface-200 bg-surface-50 px-4 py-2.5 text-sm text-surface-900 transition-colors focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20 disabled:cursor-not-allowed disabled:opacity-60 dark:border-surface-700 dark:bg-surface-900 dark:text-surface-100";
  const labelClass = "mb-1.5 block text-sm font-medium text-surface-700 dark:text-surface-300";
  const backButtonClass =
    "rounded-xl border border-surface-200 bg-surface-100 px-5 py-2.5 text-sm font-semibold text-surface-700 shadow-sm transition-colors hover:bg-surface-50 dark:border-surface-600 dark:bg-surface-800 dark:text-surface-100 dark:hover:bg-surface-700";

  if (pageState === "loading") {
    return (
      <div className="mx-auto max-w-3xl">
        <PageHeader
          className={pageHeaderClass}
          eyebrow={t.cropRecommendation}
          title={t.cropRecTitle}
          description={t.cropRecSubtitle}
        />
        <div
          role="status"
          aria-live="polite"
          className="flex flex-col items-center justify-center rounded-2xl border border-surface-200 dark:border-surface-700 bg-surface-100 dark:bg-surface-800 p-12 text-center shadow-sm sm:p-16"
        >
          <Loader2 className="mb-4 h-10 w-10 animate-spin text-primary-500" />
          <p className="text-lg font-semibold text-surface-800 dark:text-surface-100">{t.computing}</p>
        </div>
      </div>
    );
  }

  if (pageState === "result" && prediction) {
    return (
      <div className="mx-auto max-w-3xl">
        <PageHeader
          className={pageHeaderClass}
          eyebrow={t.cropRecommendation}
          title={t.datasetPredictionTitle}
          description={t.cropResultSubtitle}
          actions={
            <button
              type="button"
              onClick={() => setPageState("form")}
              className={backButtonClass}
            >
              {t.back}
            </button>
          }
        />
        <section className="rounded-2xl border border-emerald-300 bg-surface-100 dark:bg-surface-800 p-6 shadow-sm sm:p-8">
          <div className="flex items-start gap-4">
            <CheckCircle2 className="h-7 w-7 shrink-0 text-emerald-600" />
            <div className="min-w-0">
              <p className="text-sm font-medium text-surface-600 dark:text-surface-300">
                {prediction.model_inputs.state_names} ·{" "}
                {prediction.model_inputs.district_names} ·{" "}
                {translateSeasonName(prediction.model_inputs.season_names, t)}
              </p>
              <h2 className="mt-2 text-2xl font-bold text-surface-900 dark:text-surface-50 sm:text-3xl">
                {translateCropName(prediction.predicted_crop, language)}
              </h2>

            </div>
          </div>
        </section>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-3xl">
      <PageHeader
        className={pageHeaderClass}
        eyebrow={t.cropRecommendation}
        title={t.cropRecTitle}
        description={`${t.cropRecSubtitle} ${t.datasetSelectionHelp}`}
      />

      {pageState === "error" && (
        <div
          className="mb-6 rounded-xl border border-red-300 bg-surface-100 dark:bg-surface-800 p-4 text-sm text-surface-800 dark:text-surface-100"
          role="alert"
        >
          {requestError}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-6">
        <FormSection
          title={`${t.stateName} · ${t.districtName} · ${t.seasonName}`}
          description={t.cropInputHelp}
          step={1}
        >
          <div className="grid gap-5 md:grid-cols-2">
            <div>
              <label className={labelClass} htmlFor="crop-state">
                {t.stateName}
              </label>
              <select
                id="crop-state"
                className={inputClass}
                value={selection.state_names}
                disabled={statesLoading}
                required
                onChange={(event) => {
                  setSelection({
                    state_names: event.target.value,
                    district_names: "",
                    season_names: "",
                  });
                  setDistricts([]);
                  setSeasons([]);
                  setSelectedRecordKey("");
                  setRecords([]);
                  setAreaState("idle");
                  setPrediction(null);
                }}
              >
                <option value="">{t.stateName}...</option>
                {states.map((stateName) => (
                  <option key={stateName} value={stateName}>
                    {stateName}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className={labelClass} htmlFor="crop-district">
                {t.districtName}
              </label>
              <select
                id="crop-district"
                className={inputClass}
                value={selection.district_names}
                disabled={!selection.state_names || districtsLoading}
                required
                onChange={(event) => {
                  setSelection((current) => ({
                    ...current,
                    district_names: event.target.value,
                    season_names: "",
                  }));
                  setSeasons([]);
                  setSelectedRecordKey("");
                  setRecords([]);
                  setAreaState("idle");
                }}
              >
                <option value="">{t.districtName}...</option>
                {districts.map((district) => (
                  <option key={district} value={district}>
                    {district}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className={labelClass} htmlFor="crop-season">
                {t.seasonName}
              </label>
              <select
                id="crop-season"
                className={inputClass}
                value={selection.season_names}
                disabled={
                  !selection.district_names || seasonsLoading || seasons.length === 0
                }
                required
                onChange={(event) => {
                  setSelection((current) => ({
                    ...current,
                    season_names: event.target.value,
                  }));
                  setSelectedRecordKey("");
                  setRecords([]);
                  setAreaState("idle");
                }}
              >
                <option value="">{t.seasonName}...</option>
                {seasons.map((season) => (
                  <option key={season} value={season}>
                    {translateSeasonName(season, t)}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {locationsError && (
            <p className="mt-4 text-sm text-surface-700 dark:text-surface-200" role="alert">
              {locationsError}
            </p>
          )}

          {/* Live Location Weather Card (Supplementary reference) */}
          {selection.district_names && selection.state_names && (
            <section className="mt-6 rounded-xl border border-sky-300 bg-surface-100 dark:bg-surface-800 p-4">
              <div className="flex flex-col gap-2 border-b border-sky-200/70 pb-3 dark:border-sky-900 sm:flex-row sm:items-center sm:justify-between">
                <div className="flex items-center gap-2">
                  <CloudSun className="h-5 w-5 text-sky-600 dark:text-sky-400" />
                  <h3 className="text-sm font-semibold text-surface-800 dark:text-surface-100">
                    {t.cropWeatherTitle}
                  </h3>
                </div>
                <div className="flex items-center gap-1 text-xs text-surface-500 dark:text-surface-400">
                  <MapPin className="h-3 w-3" />
                  <span title={resolvedLocationName || `${selection.district_names}, ${selection.state_names}`}>
                    {resolvedLocationName || `${selection.district_names}, ${selection.state_names}`}
                  </span>
                </div>
              </div>
              <p className="mt-3 text-xs leading-relaxed text-surface-500 dark:text-surface-400">
                {t.cropWeatherSubtitle}
              </p>

              {weatherLoading ? (
                <div className="flex items-center gap-2 py-3 text-xs text-surface-500 dark:text-surface-400">
                  <Loader2 className="h-4 w-4 animate-spin text-sky-600" />
                  <span>{t.cropWeatherLoading}</span>
                </div>
              ) : weatherError ? (
                <div className="flex items-center gap-2 py-2 text-xs text-surface-700 dark:text-surface-200">
                  <AlertCircle className="h-4 w-4 shrink-0 text-amber-600" />
                  <span>{weatherError}</span>
                </div>
              ) : weather ? (
                <div className="grid grid-cols-2 gap-2 pt-1 sm:grid-cols-4">
                  <div className="rounded-lg border border-sky-200 bg-surface-100 dark:bg-surface-800 p-3 dark:border-sky-900">
                    <div className="flex items-center gap-1.5 text-xs text-surface-500 dark:text-surface-400">
                      <CloudSun className="h-3.5 w-3.5 text-sky-600" aria-hidden="true" />
                      <span>{t.temperature}</span>
                    </div>
                    <p className="mt-1 text-sm font-bold text-surface-900 dark:text-surface-50">
                      {formatWeatherMetric(weather.temperature, "°C")}
                    </p>
                    <p className="mt-0.5 truncate text-[11px] capitalize text-surface-400 dark:text-surface-500">
                      {translateWeatherCondition(weather.condition, t)}
                    </p>
                  </div>
                  <div className="rounded-lg border border-sky-200 bg-surface-100 dark:bg-surface-800 p-3 dark:border-sky-900">
                    <div className="flex items-center gap-1.5 text-xs text-surface-500 dark:text-surface-400">
                      <Droplets className="h-3.5 w-3.5 text-blue-500" />
                      <span>{t.humidity}</span>
                    </div>
                    <p className="mt-1 text-sm font-bold text-surface-900 dark:text-surface-50">
                      {formatWeatherMetric(weather.humidity, "%")}
                    </p>
                    {weather.feels_like !== null && (
                      <p className="mt-0.5 text-[11px] text-surface-400 dark:text-surface-500">
                        {t.feelsLike} {formatWeatherMetric(weather.feels_like, "°C")}
                      </p>
                    )}
                  </div>
                  <div className="rounded-lg border border-sky-200 bg-surface-100 dark:bg-surface-800 p-3 dark:border-sky-900">
                    <div className="flex items-center gap-1.5 text-xs text-surface-500 dark:text-surface-400">
                      <CloudRain className="h-3.5 w-3.5 text-indigo-500" />
                      <span>{t.rainfall}</span>
                    </div>
                    <p className="mt-1 text-sm font-bold text-surface-900 dark:text-surface-50">
                      {formatWeatherMetric(weather.precipitation, " mm")}
                    </p>
                    <p className="mt-0.5 truncate text-[11px] text-surface-400 dark:text-surface-500">
                      {weather.cloud_cover !== null
                        ? `${t.cloudCover}: ${formatWeatherMetric(weather.cloud_cover, "%")}`
                        : "—"}
                    </p>
                  </div>
                  <div className="rounded-lg border border-sky-200 bg-surface-100 dark:bg-surface-800 p-3 dark:border-sky-900">
                    <div className="flex items-center gap-1.5 text-xs text-surface-500 dark:text-surface-400">
                      <Wind className="h-3.5 w-3.5 text-teal-500" />
                      <span>{t.wind}</span>
                    </div>
                    <p className="mt-1 text-sm font-bold text-surface-900 dark:text-surface-50">
                      {formatWeatherMetric(weather.wind_speed, " km/h")}
                    </p>
                    <p className="mt-0.5 truncate text-[11px] text-surface-400 dark:text-surface-500">
                      {translateWindDirection(weather.wind_direction, t)}
                    </p>
                  </div>
                </div>
              ) : null}
            </section>
          )}
        </FormSection>

        <FormSection
          title={t.historicalAreaTitle}
          description={t.historicalAreaDescription}
          step={2}
        >
          <div className="rounded-xl border border-surface-200 dark:border-surface-700 bg-surface-50 dark:bg-surface-900 p-4">
            {!selection.district_names && (
              <p className="text-sm text-surface-600 dark:text-surface-300">{t.historicalAreaPrompt}</p>
            )}
            {selection.district_names && !selection.season_names && (
              <p className="text-sm text-surface-600 dark:text-surface-300">
                {t.historicalAreaSelectSeasonPrompt}
              </p>
            )}
            {areaState === "loading" && (
              <p className="mt-3 flex items-center gap-2 text-sm text-surface-600 dark:text-surface-300">
                <Loader2 className="h-4 w-4 animate-spin" />
                {t.historicalAreaLoading}
              </p>
            )}
            {areaState === "error" && (
              <p className="mt-3 text-sm text-surface-700 dark:text-surface-200" role="alert">
                {t.historicalAreaUnavailable}
              </p>
            )}
            {areaState === "loaded" && areaOptions.length === 0 && (
              <p className="mt-3 text-sm text-surface-600 dark:text-surface-300" role="status">
                {t.historicalAreaNoSeasonRecords.replace(
                  "{season}",
                  selection.season_names,
                )}
              </p>
            )}
            {areaState === "loaded" && areaOptions.length > 0 && (
              <div className="mt-1">
                <label className={labelClass} htmlFor="historical-area-select">
                  {t.historicalAreaTitle}
                </label>
                <select
                  id="historical-area-select"
                  className={inputClass}
                  value={selectedRecordKey}
                  required
                  onChange={(event) => setSelectedRecordKey(event.target.value)}
                >
                  <option value="">{t.historicalAreaChooseRecord}</option>
                  {areaOptions.map((option) => (
                    <option key={option.value} value={option.value}>
                      {option.label}
                    </option>
                  ))}
                </select>
              </div>
            )}
          </div>

          {selectedRecord && (
            <section
              aria-label={t.selectedHistoricalRecord}
              className="mt-5 rounded-xl border border-primary-300 bg-surface-50 dark:bg-surface-900 p-4"
            >
              <h3 className="text-sm font-semibold text-surface-800 dark:text-surface-100">
                {t.selectedHistoricalRecord}
              </h3>
              <dl className="mt-3 grid gap-x-5 gap-y-3 sm:grid-cols-2">
                <div>
                  <dt className="text-xs text-surface-500 dark:text-surface-400">{t.stateName}</dt>
                  <dd className="mt-0.5 break-words text-sm font-medium text-surface-800 dark:text-surface-100">
                    {selection.state_names}
                  </dd>
                </div>
                <div>
                  <dt className="text-xs text-surface-500 dark:text-surface-400">{t.districtName}</dt>
                  <dd className="mt-0.5 break-words text-sm font-medium text-surface-800 dark:text-surface-100">
                    {selection.district_names}
                  </dd>
                </div>
                <div>
                  <dt className="text-xs text-surface-500 dark:text-surface-400">{t.seasonName}</dt>
                  <dd className="mt-0.5 text-sm font-medium text-surface-800 dark:text-surface-100">
                    {translateSeasonName(selection.season_names, t)}
                  </dd>
                </div>
                <div>
                  <dt className="text-xs text-surface-500 dark:text-surface-400">{t.area}</dt>
                  <dd className="mt-0.5 text-sm font-medium text-surface-800 dark:text-surface-100">
                    {selectedOption?.label ?? t.historicalAreaMissingValue}
                  </dd>
                </div>
              </dl>
              {!canSubmit && Object.keys(selectedRecord.feature_issues ?? {}).length > 0 && (
                <div className="mt-4 text-sm text-surface-700 dark:text-surface-200" role="alert">
                  <p>{t.datasetFeatureUnavailable}</p>
                  <ul className="mt-1 list-inside list-disc">
                    {Object.entries(selectedRecord.feature_issues).map(([field, issue]) => (
                      <li key={field}>{issue}</li>
                    ))}
                  </ul>
                </div>
              )}
            </section>
          )}
        </FormSection>

        <FormSection
          title={t.soilImage}
          description={t.soilImagePreviewOnly}
          step={3}
        >
          <p className="mb-4 text-xs leading-relaxed text-surface-500 dark:text-surface-400">
            {t.soilModelInputNote}
          </p>
          <label className={labelClass} htmlFor="crop-soil-image">
            {t.soilImage}
          </label>
          <input
            id="crop-soil-image"
            className={`${inputClass} file:mr-3 file:rounded-lg file:border-0 file:bg-primary-50 file:px-3 file:py-1.5 file:text-sm file:font-semibold file:text-primary-700 dark:file:bg-primary-900/40 dark:file:text-primary-300`}
            type="file"
            accept="image/jpeg,image/png,image/webp"
            disabled={soilPredictionState === "loading"}
            onChange={(event) =>
              handleSoilImageChange(event.target.files?.[0])
            }
          />
          {soilImageUrl && (
            <img
              src={soilImageUrl}
              alt={t.soilImagePreviewAlt}
              className="mt-4 max-h-64 rounded-xl border border-surface-200 dark:border-surface-700 object-contain"
            />
          )}
          {soilImageError && (
            <p className="mt-3 text-sm text-surface-700 dark:text-surface-200" role="alert">
              {soilImageError}
            </p>
          )}
          {soilPredictionState === "loading" && (
            <p className="mt-3 flex items-center gap-2 text-sm text-surface-600 dark:text-surface-300" role="status">
              <Loader2 className="h-4 w-4 animate-spin" />
              {t.classifyingSoil}
            </p>
          )}
          {soilPrediction && (
            <p className="mt-3 text-sm text-surface-700 dark:text-surface-200" role="status">
              <span className="font-medium">{t.predictedSoilClass}: </span>
              <span className="font-semibold">
                {soilPrediction.predicted_class}
              </span>
              {" · "}
              {(soilPrediction.confidence * 100).toFixed(1)}%
            </p>
          )}
          {soilImageFile && soilPredictionState !== "loading" && (
            <button
              type="button"
              onClick={() => void handleSoilImagePrediction()}
              className="mt-4 rounded-xl border border-primary-500 px-4 py-2 text-sm font-semibold text-surface-800 dark:text-surface-100 transition-colors hover:bg-surface-100"
            >
              {t.classifySoil}
            </button>
          )}
        </FormSection>

        <button
          type="submit"
          disabled={!canSubmit}
          className="w-full rounded-xl bg-primary-600 px-5 py-3 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-primary-700 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {t.datasetRunPrediction}
        </button>
      </form>
    </div>
  );
}
