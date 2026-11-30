import { useEffect, useState } from "react";
import { Loader2 } from "lucide-react";
import { useLanguage } from "../contexts/LanguageContext";
import type { Translations } from "../i18n/en";
import { PageHeader } from "../components/ui/PageHeader";
import { FormSection } from "../components/ui/FormSection";
import {
  getYieldOptions,
  predictYield,
  YIELD_FEATURES,
  type YieldFeature,
  type YieldOptionsResponse,
  type YieldPredictionRequest,
  type YieldPredictionResponse,
} from "../lib/api/yieldApi";
import {
  translateCropName,
  translateSeasonName,
} from "../lib/agriculturalTranslations";

type PageState = "form" | "loading" | "result";

const EMPTY_FORM: YieldPredictionRequest = {
  Crop: "",
  State_Name: "",
  District_Name: "",
  Season: "",
};

const FEATURE_LABELS: Record<YieldFeature, keyof Translations> = {
  Crop: "crop",
  State_Name: "yieldState",
  District_Name: "yieldDistrict",
  Season: "yieldSeason",
};

const pageHeaderClass =
  "[&_p:first-child]:text-surface-600 [.dark_&_h1]:text-surface-50 [.dark_&_p]:text-surface-300 [.dark_&_p:first-child]:text-primary-400";

export default function YieldPrediction() {
  const { t, language } = useLanguage();
  const [state, setState] = useState<PageState>("form");
  const [form, setForm] = useState(EMPTY_FORM);
  const [options, setOptions] = useState<YieldOptionsResponse | null>(null);
  const [optionsLoading, setOptionsLoading] = useState(true);
  const [result, setResult] = useState<YieldPredictionResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    setOptionsLoading(true);
    getYieldOptions()
      .then((response) => {
        if (active) setOptions(response);
      })
      .catch((requestError: unknown) => {
        if (active) {
          setError(
            requestError instanceof Error
              ? requestError.message
              : t.yieldOptionsUnavailable,
          );
        }
      })
      .finally(() => {
        if (active) setOptionsLoading(false);
      });

    return () => {
      active = false;
    };
  }, [t.yieldOptionsUnavailable]);

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!options || optionsLoading || state === "loading") return;
    setError(null);
    setState("loading");
    try {
      setResult(await predictYield(form));
      setState("result");
    } catch (requestError: unknown) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : t.error,
      );
      setState("form");
    }
  };

  const inputClass =
    "w-full rounded-xl border border-surface-200 bg-surface-50 px-4 py-2.5 text-sm text-surface-900 transition-colors focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20 disabled:cursor-not-allowed disabled:opacity-60 dark:border-surface-700 dark:bg-surface-900 dark:text-surface-100";
  const labelClass = "mb-1.5 block text-sm font-medium text-surface-700 dark:text-surface-300";

  if (state === "loading") {
    return (
      <div className="mx-auto max-w-3xl">
        <PageHeader
          className={pageHeaderClass}
          eyebrow={t.yieldPrediction}
          title={t.yieldTitle}
          description={t.yieldSubtitle}
        />
        <div
          role="status"
          aria-live="polite"
          className="flex flex-col items-center justify-center rounded-2xl border border-surface-200 dark:border-surface-700 bg-surface-100 dark:bg-surface-800 p-12 text-center shadow-sm sm:p-16"
        >
          <Loader2 className="mb-4 h-10 w-10 animate-spin text-primary-500" />
          <p className="text-lg font-semibold text-surface-800 dark:text-surface-100">
            {t.predicting}
          </p>
        </div>
      </div>
    );
  }

  if (state === "result" && result) {
    const formattedYield = result.predicted_yield_per_area.toLocaleString(
      language,
      { minimumFractionDigits: 2, maximumFractionDigits: 2 },
    );
    return (
      <div className="mx-auto max-w-3xl">
        <PageHeader
          className={pageHeaderClass}
          eyebrow={t.yieldPrediction}
          title={t.yieldTitle}
          description={t.yieldSubtitle}
          actions={
            <button
              type="button"
              onClick={() => setState("form")}
              className="rounded-xl border border-surface-200 bg-surface-100 px-5 py-2.5 text-sm font-semibold text-surface-700 shadow-sm transition-colors hover:bg-surface-50 dark:border-surface-600 dark:bg-surface-800 dark:text-surface-100 dark:hover:bg-surface-700"
            >
              {t.back}
            </button>
          }
        />

        <div className="rounded-2xl border border-primary-300 bg-surface-100 dark:bg-surface-800 p-6 shadow-sm sm:p-8">
          <h2 className="text-sm font-medium text-surface-600 dark:text-surface-300">
            {t.yieldPerArea}
          </h2>
          <p className="mt-2 text-3xl font-bold text-surface-900 dark:text-surface-50 sm:text-4xl">
            {formattedYield}
          </p>
        </div>

        <section
          aria-label={t.yieldSubtitle}
          className="mt-6 rounded-2xl border border-surface-200 dark:border-surface-700 bg-surface-100 dark:bg-surface-800 p-5 shadow-sm sm:p-6"
        >
          <dl className="grid gap-x-6 gap-y-4 sm:grid-cols-2">
            {YIELD_FEATURES.map((feature) => (
              <div key={feature} className="min-w-0">
                <dt className="text-xs font-medium text-surface-500 dark:text-surface-400">
                  {t[FEATURE_LABELS[feature]]}
                </dt>
                <dd className="mt-1 break-words text-sm font-semibold text-surface-800 dark:text-surface-100">
                  {feature === "Crop"
                    ? translateCropName(result.features[feature], language)
                    : feature === "Season"
                      ? translateSeasonName(result.features[feature], t)
                      : result.features[feature]}
                </dd>
              </div>
            ))}
          </dl>
        </section>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-3xl">
      <PageHeader
        className={pageHeaderClass}
        eyebrow={t.yieldPrediction}
        title={t.yieldTitle}
        description={t.yieldSubtitle}
      />

      {error && (
        <div
          role="alert"
          className="mb-6 rounded-xl border border-red-300 bg-surface-100 dark:bg-surface-800 px-4 py-3 text-sm text-surface-800 dark:text-surface-100"
        >
          {error}
        </div>
      )}

      <form
        onSubmit={handleSubmit}
        aria-busy={optionsLoading}
        className="space-y-6"
      >
        <FormSection
          title={`${t.crop} · ${t.location}`}
          description={t.yieldSubtitle}
          step={1}
        >
          <div className="grid gap-5 md:grid-cols-2">
            {YIELD_FEATURES.map((feature) => {
              const categories =
                feature === "District_Name"
                  ? (form.State_Name
                      ? options?.districts_by_state[form.State_Name]
                      : undefined) ?? []
                  : options?.features[feature] ?? [];

              return (
                <div key={feature}>
                  <label htmlFor={feature} className={labelClass}>
                    {t[FEATURE_LABELS[feature]]}
                  </label>
                  <select
                    id={feature}
                    value={form[feature]}
                    onChange={(event) =>
                      setForm((previous) =>
                        feature === "State_Name"
                          ? {
                              ...previous,
                              State_Name: event.target.value,
                              District_Name: "",
                            }
                          : {
                              ...previous,
                              [feature]: event.target.value,
                            },
                      )
                    }
                    className={inputClass}
                    required
                    disabled={
                      optionsLoading ||
                      !options ||
                      (feature === "District_Name" && !form.State_Name)
                    }
                  >
                    <option value="">
                      {optionsLoading
                        ? t.loading
                        : !options && error
                          ? t.yieldOptionsUnavailable
                          : `${t[FEATURE_LABELS[feature]]}...`}
                    </option>
                    {categories.map((category) => (
                      <option value={category} key={category}>
                        {feature === "Crop"
                          ? translateCropName(category, language)
                          : feature === "Season"
                            ? translateSeasonName(category, t)
                            : category}
                      </option>
                    ))}
                  </select>
                </div>
              );
            })}
          </div>

          {optionsLoading && (
            <p
              role="status"
              aria-live="polite"
              className="mt-4 flex items-center gap-2 text-sm text-surface-500 dark:text-surface-400"
            >
              <Loader2 className="h-4 w-4 animate-spin text-primary-500" />
              {t.loading}
            </p>
          )}
        </FormSection>

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={!options || optionsLoading}
            className="w-full rounded-xl bg-primary-600 px-8 py-3 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-primary-700 disabled:cursor-not-allowed disabled:opacity-50 sm:w-auto"
          >
            {t.predictYield}
          </button>
        </div>
      </form>
    </div>
  );
}
