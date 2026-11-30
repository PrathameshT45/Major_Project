import { useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  BarChart3,
  Bot,
  Bug,
  Check,
  ChevronRight,
  ClipboardList,
  CloudSun,
  Droplets,
  Leaf,
  Lightbulb,
  LocateFixed,
  MapPin,
  Radio,
  ScanLine,
  Sprout,
  TrendingUp,
  Wheat,
} from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { useLanguage } from "../contexts/LanguageContext";

const PLOTS = ["sugarcane", "wheat", "cotton"] as const;
type Plot = (typeof PLOTS)[number];

const PLOT_DATA: Record<Plot, { moisture: string; irrigation: "fieldIrrigationValue" | "fieldTodayIrrigationValue"; health: "healthy" | "fieldMonitor" | "fieldNeedsWater" }> = {
  sugarcane: { moisture: "68%", irrigation: "fieldIrrigationValue", health: "healthy" },
  wheat: { moisture: "54%", irrigation: "fieldTodayIrrigationValue", health: "fieldMonitor" },
  cotton: { moisture: "47%", irrigation: "fieldTodayIrrigationValue", health: "fieldNeedsWater" },
};

export default function Landing() {
  const { t } = useLanguage();
  const { status } = useAuth();
  const [activePlot, setActivePlot] = useState<Plot>("sugarcane");
  const primaryLink = status === "authenticated" ? "/dashboard" : "/sign-up";
  const field = PLOT_DATA[activePlot];

  const features = [
    { icon: Wheat, title: t.featCropRec, desc: t.featCropRecDesc, color: "bg-primary-50 text-primary-700 dark:bg-primary-900/30 dark:text-primary-300", link: "/crop-recommendation" },
    { icon: Bug, title: t.featDisease, desc: t.featDiseaseDesc, color: "bg-orange-50 text-orange-700 dark:bg-orange-900/20 dark:text-orange-300", link: "/disease-detection" },
    { icon: TrendingUp, title: t.featYield, desc: t.featYieldDesc, color: "bg-blue-50 text-blue-700 dark:bg-blue-900/20 dark:text-blue-300", link: "/yield-prediction" },
    { icon: Droplets, title: t.featIrrigation, desc: t.featIrrigationDesc, color: "bg-cyan-50 text-cyan-700 dark:bg-cyan-900/20 dark:text-cyan-300", link: "/irrigation" },
    { icon: CloudSun, title: t.featWeather, desc: t.featWeatherDesc, color: "bg-amber-50 text-amber-700 dark:bg-amber-900/20 dark:text-amber-300", link: "/weather" },
    { icon: Bot, title: t.featAssistant, desc: t.featAssistantDesc, color: "bg-violet-50 text-violet-700 dark:bg-violet-900/20 dark:text-violet-300", link: "/assistant" },
  ];

  const steps = [
    { icon: ClipboardList, title: t.howStep1Title, desc: t.howStep1Desc, step: "01" },
    { icon: Lightbulb, title: t.howStep2Title, desc: t.howStep2Desc, step: "02" },
    { icon: BarChart3, title: t.howStep3Title, desc: t.howStep3Desc, step: "03" },
  ];

  const stats = [
    { value: t.landingStatToolsValue, label: t.landingStatToolsLabel },
    { value: t.landingStatLanguagesValue, label: t.landingStatLanguagesLabel },
    { value: t.landingStatWorkspaceValue, label: t.landingStatWorkspaceLabel },
  ];

  return (
    <div className="overflow-hidden bg-white dark:bg-surface-900">
      <section className="landing-grid relative bg-surface-50 dark:bg-surface-900">
        <div className="pointer-events-none absolute -right-40 top-0 h-[500px] w-[500px] rounded-full bg-primary-100/70 blur-3xl dark:bg-primary-900/10" />
        <div className="relative mx-auto max-w-[1200px] px-5 pb-10 pt-14 sm:px-8 sm:pt-20 lg:pb-14 lg:pt-24">
          <div className="max-w-4xl">
            <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-primary-200 bg-white px-3.5 py-2 text-[11px] font-bold uppercase tracking-[0.14em] text-primary-800 shadow-sm dark:border-primary-800 dark:bg-surface-800 dark:text-primary-300">
              <span className="relative flex h-2 w-2">
                <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-primary-400 opacity-60" />
                <span className="relative inline-flex h-2 w-2 rounded-full bg-primary-500" />
              </span>
              {t.heroEyebrow}
            </div>
            <h1 className="max-w-4xl text-[42px] font-bold leading-[1.08] tracking-[-0.04em] text-surface-900 sm:text-6xl lg:text-[72px] dark:text-white">
              {t.heroTitleLine1}{" "}
              <span className="relative whitespace-nowrap text-primary-700 dark:text-primary-400">
                {t.heroTitleAccent}
                <svg className="absolute -bottom-2 left-0 h-3 w-full text-primary-300 dark:text-primary-700" viewBox="0 0 300 12" fill="none" preserveAspectRatio="none" aria-hidden="true">
                  <path d="M2 9C75 2 190 2 298 7" stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
                </svg>
              </span>
            </h1>
            <p className="mt-7 max-w-2xl text-base leading-7 text-surface-600 sm:text-lg dark:text-surface-300">
              {t.heroDescription}
            </p>
            <div className="mt-8 flex flex-col gap-3 sm:flex-row">
              <Link to={primaryLink} className="inline-flex min-h-13 items-center justify-center gap-2 rounded-xl bg-primary-600 px-6 text-sm font-semibold text-white shadow-lg shadow-primary-900/10 transition-all hover:-translate-y-0.5 hover:bg-primary-700 hover:shadow-xl">
                {status === "authenticated" ? t.openDashboard : t.startFreeTrial}
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link to="/sign-in" className="inline-flex min-h-13 items-center justify-center gap-2 rounded-xl border border-surface-300 bg-white px-6 text-sm font-semibold text-surface-700 transition-all hover:border-primary-300 hover:bg-primary-50 hover:text-primary-800 dark:border-surface-700 dark:bg-surface-800 dark:text-surface-200 dark:hover:bg-surface-700">
                <ScanLine className="h-4 w-4 text-primary-600" />
                {status === "authenticated" ? t.navSimulator : t.exploreSimulator}
              </Link>
            </div>
            <div className="mt-6 flex flex-wrap items-center gap-x-5 gap-y-2 text-xs font-medium text-surface-500 dark:text-surface-400">
              {[t.authSecureNote.split(".")[0], t.landingStatLanguagesLabel, t.landingStatWorkspaceLabel].map((item) => (
                <span key={item} className="inline-flex items-center gap-1.5">
                  <Check className="h-3.5 w-3.5 text-primary-600" />
                  {item}
                </span>
              ))}
            </div>
          </div>
        </div>
      </section>

      <section id="simulator" className="relative mx-auto -mt-1 max-w-[1200px] scroll-mt-24 px-5 pb-16 sm:px-8 lg:pb-24">
        <div className="field-preview overflow-hidden rounded-[24px] border border-primary-900/20 bg-primary-950 shadow-[0_30px_80px_-30px_rgba(20,83,45,0.65)]">
          <div className="flex flex-col gap-3 border-b border-white/10 bg-primary-950/90 px-4 py-4 sm:flex-row sm:items-center sm:justify-between sm:px-6">
            <div className="flex items-center gap-2.5 text-[11px] font-bold tracking-[0.16em] text-primary-100">
              <Radio className="h-4 w-4 text-primary-400" />
              {t.fieldPreviewTitle}
            </div>
            <span className="w-fit rounded-full border border-white/10 bg-white/5 px-3 py-1 text-[10px] font-semibold uppercase tracking-wider text-primary-200">{t.sampleData}</span>
          </div>

          <div className="relative min-h-[390px] sm:min-h-[460px]">
            <img src="/images/field-hero.jpg" alt="Lush sugarcane field in warm sunlight" className="absolute inset-0 h-full w-full object-cover" />
            <div className="absolute inset-0 bg-gradient-to-t from-primary-950/95 via-primary-950/15 to-primary-950/25" />
            <div className="absolute inset-0 bg-[linear-gradient(90deg,rgba(20,83,45,.12)_1px,transparent_1px),linear-gradient(rgba(20,83,45,.12)_1px,transparent_1px)] bg-[size:80px_80px]" />

            <div className="absolute left-4 right-4 top-4 flex flex-col gap-3 sm:left-6 sm:right-6 sm:top-6 sm:flex-row sm:items-start sm:justify-between">
              <div className="flex items-center gap-2 rounded-full border border-white/20 bg-primary-950/55 px-3 py-2 text-xs font-medium text-white backdrop-blur-md">
                <MapPin className="h-3.5 w-3.5 text-primary-300" />
                15.8476° N, 74.4977° E · 12.5 Acres
              </div>
              <div className="flex w-fit rounded-xl border border-white/15 bg-primary-950/60 p-1 backdrop-blur-md" role="tablist" aria-label={t.sampleFieldPlots}>
                {PLOTS.map((plot) => (
                  <button
                    key={plot}
                    type="button"
                    role="tab"
                    aria-selected={activePlot === plot}
                    onClick={() => setActivePlot(plot)}
                    className={`rounded-lg px-3 py-2 text-xs font-semibold transition-colors ${activePlot === plot ? "bg-primary-500 text-primary-950 shadow-sm" : "text-white/75 hover:bg-white/10 hover:text-white"}`}
                  >
                    {plot === "sugarcane" ? t.plotSugarcane : plot === "wheat" ? t.plotWheat : t.plotCotton}
                  </button>
                ))}
              </div>
            </div>

            <div className="absolute left-[12%] top-[38%] hidden items-center gap-2 rounded-full border border-primary-300/40 bg-primary-950/55 px-3 py-1.5 text-xs font-medium text-primary-100 backdrop-blur-sm sm:flex">
              <LocateFixed className="h-3.5 w-3.5 text-primary-300" />
              NDVI 0.82
            </div>
            <div className="absolute right-[14%] top-[48%] hidden h-16 w-16 items-center justify-center rounded-full border border-primary-300/50 bg-primary-400/10 sm:flex">
              <span className="h-3 w-3 rounded-full bg-primary-300 shadow-[0_0_20px_6px_rgba(134,239,172,.45)]" />
            </div>

            <div className="absolute inset-x-4 bottom-4 grid gap-2 sm:inset-x-6 sm:bottom-6 sm:grid-cols-3">
              {[
                { icon: Droplets, label: t.soilMoistureLabel, value: field.moisture },
                { icon: CloudSun, label: t.nextIrrigationLabel, value: t[field.irrigation] },
                { icon: Leaf, label: t.featDisease, value: t[field.health] },
              ].map((metric) => (
                <div key={metric.label} className="flex items-center gap-3 rounded-2xl border border-white/15 bg-white/95 p-3.5 shadow-lg backdrop-blur-md sm:p-4 dark:bg-surface-800/95">
                  <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-primary-50 text-primary-700 dark:bg-primary-900/40 dark:text-primary-300">
                    <metric.icon className="h-5 w-5" />
                  </span>
                  <span className="min-w-0">
                    <span className="block text-[11px] font-semibold uppercase tracking-wider text-surface-400">{metric.label}</span>
                    <span className="mt-0.5 block truncate text-sm font-bold text-surface-900 dark:text-white">{metric.value}</span>
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div id="impact" className="mx-auto grid max-w-4xl scroll-mt-28 grid-cols-3 divide-x divide-surface-200 py-10 dark:divide-surface-700">
          {stats.map((stat) => (
            <div key={stat.label} className="px-3 text-center sm:px-8">
              <p className="text-3xl font-bold tracking-tight text-primary-700 sm:text-4xl dark:text-primary-400">{stat.value}</p>
              <p className="mx-auto mt-2 max-w-32 text-xs leading-5 text-surface-500 sm:text-sm dark:text-surface-400">{stat.label}</p>
            </div>
          ))}
        </div>
      </section>

      <section id="solutions" className="scroll-mt-24 border-t border-surface-100 bg-white py-20 sm:py-24 dark:border-surface-800 dark:bg-surface-900">
        <div className="mx-auto max-w-[1200px] px-5 sm:px-8">
          <div className="flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
            <div className="max-w-2xl">
              <p className="mb-4 text-[11px] font-bold tracking-[0.2em] text-primary-700 dark:text-primary-400">{t.featuresEyebrow}</p>
              <h2 className="text-3xl font-bold leading-tight tracking-[-0.03em] text-surface-900 sm:text-4xl dark:text-white">{t.featuresHeadline}</h2>
              <p className="mt-4 text-base leading-7 text-surface-500 dark:text-surface-400">{t.featuresDescription}</p>
            </div>
            <Link to={primaryLink} className="hidden shrink-0 items-center gap-2 text-sm font-semibold text-primary-700 hover:gap-3 dark:text-primary-400">
              {status === "authenticated" ? t.openDashboard : t.startFreeTrial}
              <ArrowRight className="h-4 w-4" />
            </Link>
          </div>

          <div className="mt-12 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {features.map((feature, index) => (
              <Link
                key={feature.title}
                to={feature.link}
                className="group rounded-2xl border border-surface-200 bg-white p-6 transition-all hover:-translate-y-1 hover:border-primary-300 hover:shadow-xl hover:shadow-primary-900/5 dark:border-surface-700 dark:bg-surface-800 dark:hover:border-primary-700"
              >
                <div className="flex items-start justify-between">
                  <span className={`flex h-12 w-12 items-center justify-center rounded-2xl ${feature.color}`}>
                    <feature.icon className="h-6 w-6" />
                  </span>
                  <span className="text-xs font-bold text-surface-300 dark:text-surface-500">0{index + 1}</span>
                </div>
                <h3 className="mt-6 text-lg font-bold text-surface-900 dark:text-white">{feature.title}</h3>
                <p className="mt-2 text-sm leading-6 text-surface-500 dark:text-surface-400">{feature.desc}</p>
                <span className="mt-5 inline-flex items-center gap-1.5 text-xs font-semibold text-primary-700 transition-all group-hover:gap-3 dark:text-primary-400">
                  {t.getStarted}
                  <ChevronRight className="h-3.5 w-3.5" />
                </span>
              </Link>
            ))}
          </div>
        </div>
      </section>

      <section className="bg-surface-50 py-20 sm:py-24 dark:bg-surface-800/30">
        <div className="mx-auto max-w-[1200px] px-5 sm:px-8">
          <div className="text-center">
            <p className="mb-4 text-[11px] font-bold tracking-[0.2em] text-primary-700 dark:text-primary-400">{t.stepsEyebrow}</p>
            <h2 className="text-3xl font-bold tracking-[-0.03em] text-surface-900 sm:text-4xl dark:text-white">{t.howItHelps}</h2>
          </div>
          <div className="relative mt-12 grid gap-5 md:grid-cols-3">
            <div className="absolute left-[16%] right-[16%] top-11 hidden border-t border-dashed border-primary-300 md:block dark:border-primary-800" />
            {steps.map((step) => (
              <div key={step.step} className="relative rounded-2xl border border-surface-200 bg-white p-7 dark:border-surface-700 dark:bg-surface-800">
                <div className="flex items-center justify-between">
                  <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-primary-600 text-white shadow-lg shadow-primary-900/10">
                    <step.icon className="h-5 w-5" />
                  </span>
                  <span className="font-display text-3xl text-primary-100 dark:text-primary-900">{step.step}</span>
                </div>
                <h3 className="mt-6 text-lg font-bold text-surface-900 dark:text-white">{step.title}</h3>
                <p className="mt-2 text-sm leading-6 text-surface-500 dark:text-surface-400">{step.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="bg-white px-5 py-16 sm:px-8 sm:py-20 dark:bg-surface-900">
        <div className="cta-panel relative mx-auto max-w-[1200px] overflow-hidden rounded-[28px] bg-primary-900 px-6 py-14 text-center sm:px-12 sm:py-20">
          <div className="absolute -left-24 -top-24 h-72 w-72 rounded-full border-[40px] border-white/5" />
          <div className="absolute -bottom-32 -right-20 h-80 w-80 rounded-full border-[50px] border-primary-400/10" />
          <div className="relative mx-auto max-w-2xl">
            <span className="mx-auto mb-5 flex h-12 w-12 items-center justify-center rounded-2xl bg-white/10 text-primary-200">
              <Sprout className="h-6 w-6" />
            </span>
            <p className="mb-4 text-[11px] font-bold tracking-[0.2em] text-primary-300">{t.ctaEyebrow}</p>
            <h2 className="text-3xl font-bold tracking-[-0.03em] text-white sm:text-4xl">{t.ctaHeadline}</h2>
            <p className="mx-auto mt-4 max-w-xl text-sm leading-6 text-primary-100 sm:text-base">{t.ctaDescription}</p>
            <Link to={primaryLink} className="mt-8 inline-flex min-h-13 items-center justify-center gap-2 rounded-xl bg-white px-6 text-sm font-semibold text-primary-800 shadow-xl transition-all hover:-translate-y-0.5 hover:bg-primary-50">
              {status === "authenticated" ? t.openDashboard : t.startFreeTrial}
              <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
