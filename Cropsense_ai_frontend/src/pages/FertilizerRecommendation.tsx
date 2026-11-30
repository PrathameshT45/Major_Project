import { useState } from "react";
import { Loader2 } from "lucide-react";
import { useLanguage } from "../contexts/LanguageContext";
import type { Translations } from "../i18n/en";
import { PageHeader } from "../components/ui/PageHeader";
import { FormSection } from "../components/ui/FormSection";
import {
  recommendFertilizer,
  type FertilizerRecommendRequest,
} from "../lib/api/fertilizerApi";
import { translateFertilizerName } from "../lib/fertilizerNameTranslation.mjs";

type FertilizerForm = Record<keyof FertilizerRecommendRequest, string>;

const EMPTY_FORM: FertilizerForm = {
  temperature: "",
  moisture: "",
  rainfall: "",
  ph: "",
  nitrogen: "",
  phosphorous: "",
  potassium: "",
  carbon: "",
  soil: "",
  crop: "",
};

const NUMERIC_FIELDS = [
  "temperature",
  "moisture",
  "rainfall",
  "ph",
  "nitrogen",
  "phosphorous",
  "potassium",
  "carbon",
] as const satisfies readonly (keyof FertilizerRecommendRequest)[];

const FIELD_LABELS: Record<
  keyof FertilizerRecommendRequest,
  keyof Translations
> = {
  temperature: "fertilizerTemperature",
  moisture: "fertilizerMoisture",
  rainfall: "fertilizerRainfall",
  ph: "fertilizerPh",
  nitrogen: "fertilizerNitrogen",
  phosphorous: "fertilizerPhosphorous",
  potassium: "fertilizerPotassium",
  carbon: "fertilizerCarbon",
  soil: "fertilizerSoil",
  crop: "fertilizerCrop",
};

const FIELD_GROUPS: {
  title: keyof Translations;
  fields: (keyof FertilizerRecommendRequest)[];
}[] = [
  {
    title: "temperature",
    fields: ["temperature", "moisture", "rainfall"],
  },
  {
    title: "soilType",
    fields: ["ph", "nitrogen", "phosphorous", "potassium", "carbon"],
  },
  {
    title: "crop",
    fields: ["soil", "crop"],
  },
];



const pageHeaderClass =
  "[&_p:first-child]:text-surface-600 [.dark_&_h1]:text-surface-50 [.dark_&_p]:text-surface-300 [.dark_&_p:first-child]:text-primary-400";

export default function FertilizerRecommendation() {
  const { language, t } = useLanguage();
  const [form, setForm] = useState(EMPTY_FORM);
  const [submittedForm, setSubmittedForm] = useState<FertilizerForm | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [recommendation, setRecommendation] = useState<string | null>(null);

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (loading) return;
    setError(null);
    setLoading(true);
    setSubmittedForm({ ...form });

    const request: FertilizerRecommendRequest = {
      ...form,
      temperature: Number(form.temperature),
      moisture: Number(form.moisture),
      rainfall: Number(form.rainfall),
      ph: Number(form.ph),
      nitrogen: Number(form.nitrogen),
      phosphorous: Number(form.phosphorous),
      potassium: Number(form.potassium),
      carbon: Number(form.carbon),
    };

    try {
      const response = await recommendFertilizer(request);
      setRecommendation(response.recommended_fertilizer);
    } catch (requestError: unknown) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : t.fertilizerRequestFailed,
      );
    } finally {
      setLoading(false);
    }
  };

  const inputClass =
    "w-full rounded-xl border border-surface-200 bg-surface-50 px-4 py-2.5 text-sm text-surface-900 transition-colors placeholder:text-surface-400 focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20 dark:border-surface-700 dark:bg-surface-900 dark:text-surface-100 dark:placeholder:text-surface-500";
  const labelClass = "mb-1.5 block text-sm font-medium text-surface-700 dark:text-surface-300";

  if (loading) {
    return (
      <div className="mx-auto max-w-3xl">
        <PageHeader
          className={pageHeaderClass}
          eyebrow={t.fertilizerRecommendation}
          title={t.fertilizerTitle}
          description={t.fertilizerSubtitle}
        />
        <div
          role="status"
          aria-live="polite"
          className="flex flex-col items-center justify-center rounded-2xl border border-surface-200 dark:border-surface-700 bg-surface-100 dark:bg-surface-800 p-12 text-center shadow-sm sm:p-16"
        >
          <Loader2 className="mb-4 h-10 w-10 animate-spin text-primary-500" />
          <p className="text-lg font-semibold text-surface-800 dark:text-surface-100">
            {t.fertilizerLoading}
          </p>
        </div>
      </div>
    );
  }

  if (recommendation) {
    const recap = submittedForm ?? form;
    return (
      <div className="mx-auto max-w-3xl">
        <PageHeader
          className={pageHeaderClass}
          eyebrow={t.fertilizerRecommendation}
          title={t.fertilizerTitle}
          description={t.fertilizerSubtitle}
          actions={
            <button
              type="button"
              onClick={() => setRecommendation(null)}
              className="rounded-xl border border-surface-200 bg-surface-100 px-5 py-2.5 text-sm font-semibold text-surface-700 shadow-sm transition-colors hover:bg-surface-50 dark:border-surface-600 dark:bg-surface-800 dark:text-surface-100 dark:hover:bg-surface-700"
            >
              {t.back}
            </button>
          }
        />

        <div className="rounded-2xl border border-primary-300 bg-surface-100 dark:bg-surface-800 p-6 shadow-sm sm:p-8">
          <p className="text-sm font-medium text-surface-600 dark:text-surface-300">
            {t.fertilizerResultLabel}
          </p>
          <p className="mt-2 text-2xl font-bold text-surface-900 dark:text-surface-50 sm:text-3xl">
            {translateFertilizerName(recommendation, language)}
          </p>
        </div>

        <section
          aria-label={t.fertilizerSubtitle}
          className="mt-6 rounded-2xl border border-surface-200 dark:border-surface-700 bg-surface-100 dark:bg-surface-800 p-5 shadow-sm sm:p-6"
        >
          <dl className="grid gap-x-6 gap-y-4 sm:grid-cols-2">
            {(Object.keys(FIELD_LABELS) as (keyof FertilizerRecommendRequest)[]).map(
              (field) => (
                <div key={field} className="min-w-0">
                  <dt className="text-xs font-medium text-surface-500 dark:text-surface-400">
                    {t[FIELD_LABELS[field]]}
                  </dt>
                  <dd className="mt-1 break-words text-sm font-semibold text-surface-800 dark:text-surface-100">
                    {recap[field] || "—"}
                  </dd>
                </div>
              ),
            )}
          </dl>
        </section>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-3xl">
      <PageHeader
        className={pageHeaderClass}
        eyebrow={t.fertilizerRecommendation}
        title={t.fertilizerTitle}
        description={t.fertilizerSubtitle}
      />

      {error && (
        <div
          role="alert"
          className="mb-6 rounded-xl border border-red-300 bg-surface-100 dark:bg-surface-800 px-4 py-3 text-sm text-surface-800 dark:text-surface-100"
        >
          <p>{t.fertilizerRequestFailed}</p>
          {error !== t.fertilizerRequestFailed && (
            <p className="mt-1">{error}</p>
          )}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-6">
        {FIELD_GROUPS.map((group, index) => (
          <FormSection
            key={group.title}
            title={t[group.title]}
            step={index + 1}
          >
            <div className="grid gap-5 md:grid-cols-2">
              {group.fields.map((field) => {
                const numeric = NUMERIC_FIELDS.includes(
                  field as (typeof NUMERIC_FIELDS)[number],
                );
                return (
                  <div key={field}>
                    <label htmlFor={`fertilizer-${field}`} className={labelClass}>
                      {t[FIELD_LABELS[field]]}
                    </label>
                    <input
                      id={`fertilizer-${field}`}
                      type={numeric ? "number" : "text"}
                      step={numeric ? "any" : undefined}
                      value={form[field]}
                      onChange={(event) =>
                        setForm((previous) => ({
                          ...previous,
                          [field]: event.target.value,
                        }))
                      }
                      className={inputClass}
                      required
                    />
                  </div>
                );
              })}
            </div>
          </FormSection>
        ))}

        <div className="flex justify-end">
          <button
            type="submit"
            className="w-full rounded-xl bg-primary-600 px-8 py-3 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-primary-700 focus-visible:ring-2 focus-visible:ring-primary-500 focus-visible:ring-offset-2 sm:w-auto"
          >
            {t.fertilizerSubmit}
          </button>
        </div>
      </form>
    </div>
  );
}
