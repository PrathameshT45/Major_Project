import { Outlet, Link } from "react-router-dom";
import { ArrowLeft, Bug, Droplets, ShieldCheck, Sprout, TrendingUp, Wheat } from "lucide-react";
import { DarkModeToggle } from "../components/ui/DarkModeToggle";
import { useLanguage } from "../contexts/LanguageContext";

const PANEL_FEATURES = [
  { key: "featCropRec", Icon: Wheat },
  { key: "featDisease", Icon: Bug },
  { key: "featIrrigation", Icon: Droplets },
  { key: "featYield", Icon: TrendingUp },
] as const;

export default function AuthLayout() {
  const { t } = useLanguage();

  return (
    <div className="min-h-screen bg-white lg:grid lg:grid-cols-[46%_54%] dark:bg-surface-900">
      <aside className="auth-visual relative hidden min-h-screen overflow-hidden lg:flex lg:flex-col">
        <img src="/images/field-hero.jpg" alt="" className="absolute inset-0 h-full w-full object-cover" />
        <div className="absolute inset-0 bg-gradient-to-b from-primary-950/80 via-primary-950/55 to-primary-950/95" />
        <div className="absolute -left-24 top-1/3 h-80 w-80 rounded-full border-[50px] border-primary-300/10" />

        <Link to="/" className="relative z-10 flex w-fit items-center gap-3 p-10 xl:p-12">
          <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-white/15 text-white ring-1 ring-white/20 backdrop-blur-sm">
            <Sprout className="h-6 w-6" />
          </span>
          <span>
            <span className="block text-xl font-bold tracking-tight text-white">{t.appName}</span>
            <span className="mt-1 block text-[10px] font-semibold uppercase tracking-[0.22em] text-primary-200">{t.appTagline}</span>
          </span>
        </Link>

        <div className="relative z-10 mt-auto p-10 xl:p-12">
          <span className="mb-6 inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/10 px-3 py-1.5 text-[10px] font-bold uppercase tracking-[0.16em] text-primary-100 backdrop-blur-sm">
            <span className="h-1.5 w-1.5 rounded-full bg-primary-300" />
            {t.heroEyebrow}
          </span>
          <h1 className="whitespace-pre-line text-4xl font-bold leading-[1.12] tracking-[-0.035em] text-white xl:text-5xl">
            {t.authPanelTagline}
          </h1>
          <p className="mt-5 max-w-md text-sm leading-6 text-primary-100/85">{t.heroDescription}</p>

          <div className="mt-8 grid grid-cols-3 gap-4 border-y border-white/15 py-6">
            {[
              { value: t.authPanelStat1Value, label: t.authPanelStat1Label },
              { value: t.authPanelStat2Value, label: t.authPanelStat2Label },
              { value: t.authPanelStat3Value, label: t.authPanelStat3Label },
            ].map((stat) => (
              <div key={stat.label}>
                <p className="text-2xl font-bold text-white">{stat.value}</p>
                <p className="mt-1 text-[11px] text-primary-200">{stat.label}</p>
              </div>
            ))}
          </div>

          <div className="mt-7 flex flex-wrap gap-2">
            {PANEL_FEATURES.map(({ key, Icon }) => (
              <span key={key} className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/10 px-3 py-2 text-xs font-medium text-primary-50 backdrop-blur-sm">
                <Icon className="h-3.5 w-3.5 text-primary-300" />
                {t[key]}
              </span>
            ))}
          </div>
        </div>
      </aside>

      <div className="flex min-h-screen flex-col">
        <header className="flex items-center justify-between border-b border-surface-100 px-5 py-4 sm:px-8 dark:border-surface-800">
          <Link to="/" className="inline-flex min-h-10 items-center gap-2 rounded-lg text-xs font-semibold text-surface-500 transition-colors hover:text-primary-700 dark:text-surface-400 dark:hover:text-primary-400">
            <ArrowLeft className="h-4 w-4" />
            {t.authBackHome}
          </Link>
          <div className="flex items-center gap-3">
            <Link to="/" className="flex items-center gap-2 lg:hidden">
              <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary-600 text-white">
                <Sprout className="h-4 w-4" />
              </span>
              <span className="text-base font-bold text-surface-900 dark:text-white">{t.appName}</span>
            </Link>
            <DarkModeToggle />
          </div>
        </header>

        <main className="flex flex-1 items-center justify-center px-5 py-10 sm:px-8 sm:py-12">
          <div className="w-full max-w-[430px]">
            <Outlet />
            <div className="mt-8 flex items-start justify-center gap-2 border-t border-surface-100 pt-6 text-center text-[11px] leading-5 text-surface-400 dark:border-surface-800">
              <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-primary-500" />
              <span>{t.authSecureNote}</span>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}
