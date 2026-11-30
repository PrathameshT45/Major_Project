import { useState, useCallback, useEffect, useRef, type DragEvent } from "react";
import { useLocation } from "react-router-dom";
import {
  Loader2,
  RotateCcw,
  History,
  Trash2,
  Clock,
  CheckCircle2,
  AlertTriangle,
  AlertCircle,
  Upload,
} from "lucide-react";
import { useLanguage } from "../contexts/LanguageContext";
import { predictDisease, type DiseasePredictResponse } from "../lib/api/diseaseApi";
import {
  saveDiseaseScan,
  getDiseaseHistory,
  loadDiseaseHistory,
  clearDiseaseHistory,
  type DiseaseHistoryRecord,
} from "../lib/diseaseHistory";
import ImagePreview from "../components/disease/ImagePreview";
import DiseaseResultComponent from "../components/disease/DiseaseResult";
import { PageHeader } from "../components/ui/PageHeader";

type PageState = "upload" | "loading" | "result" | "error";

export default function DiseaseDetection() {
  const { t } = useLanguage();
  const location = useLocation();
  const [state, setState] = useState<PageState>("upload");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [imageUrl, setImageUrl] = useState("");
  const [prediction, setPrediction] = useState<DiseasePredictResponse | null>(null);
  const [errorMessage, setErrorMessage] = useState("");
  const [history, setHistory] = useState<DiseaseHistoryRecord[]>(() => getDiseaseHistory());
  const [historyLoading, setHistoryLoading] = useState(true);
  const [historyError, setHistoryError] = useState(false);
  const [showHistory, setShowHistory] = useState(
    () => typeof window !== "undefined" && window.location.hash === "#history",
  );
  const [isDragging, setIsDragging] = useState(false);
  const requestId = useRef(0);
  const historySectionRef = useRef<HTMLElement>(null);

  const refreshHistory = useCallback(async (isActive: () => boolean = () => true) => {
    setHistoryLoading(true);
    setHistoryError(false);
    try {
      const records = await loadDiseaseHistory();
      if (isActive()) setHistory(records);
    } catch {
      if (isActive()) setHistoryError(true);
    } finally {
      if (isActive()) setHistoryLoading(false);
    }
  }, []);

  useEffect(() => {
    let isMounted = true;
    void refreshHistory(() => isMounted);
    return () => {
      isMounted = false;
    };
  }, [refreshHistory]);

  useEffect(() => {
    if (location.hash === "#history") setShowHistory(true);
  }, [location.hash]);

  useEffect(() => {
    if (!showHistory || location.hash !== "#history") return;

    const frame = window.requestAnimationFrame(() => {
      const section = historySectionRef.current;
      if (!section) return;
      section.focus({ preventScroll: true });
      section.scrollIntoView({
        behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches
          ? "auto"
          : "smooth",
        block: "start",
      });
    });

    return () => window.cancelAnimationFrame(frame);
  }, [location.hash, showHistory]);

  useEffect(() => {
    if (!imageUrl) return;
    return () => URL.revokeObjectURL(imageUrl);
  }, [imageUrl]);

  useEffect(() => {
    return () => {
      requestId.current += 1;
    };
  }, []);

  const analyzeImage = useCallback(async (file: File) => {
    const activeRequestId = ++requestId.current;
    setPrediction(null);
    setErrorMessage("");
    setState("loading");

    try {
      const result = await predictDisease(file);
      if (requestId.current !== activeRequestId) return;

      setPrediction(result);
      setState("result");
      const savedRecord = saveDiseaseScan({
        predicted_disease: result.predicted_disease,
        confidence: result.confidence,
        predicted_crop: result.predicted_crop,
        filename: file.name,
      });
      setHistory((current) => [
        savedRecord,
        ...current.filter((record) => record.id !== savedRecord.id),
      ]);
      setHistoryError(false);
    } catch (error: unknown) {
      if (requestId.current !== activeRequestId) return;
      setErrorMessage(
        error instanceof Error ? error.message : t.unableToProcess,
      );
      setState("error");
    }
  }, [t.unableToProcess]);

  const handleImageSelect = useCallback((file: File) => {
    setSelectedFile(file);
    setImageUrl(URL.createObjectURL(file));
    void analyzeImage(file);
  }, [analyzeImage]);

  const handleFile = useCallback(
    (file: File | undefined) => {
      if (file?.type.startsWith("image/")) handleImageSelect(file);
    },
    [handleImageSelect],
  );

  const handleDrop = useCallback(
    (event: DragEvent<HTMLDivElement>) => {
      event.preventDefault();
      setIsDragging(false);
      handleFile(event.dataTransfer.files[0]);
    },
    [handleFile],
  );

  const handleClear = useCallback(() => {
    requestId.current += 1;
    setSelectedFile(null);
    setImageUrl("");
    setPrediction(null);
    setErrorMessage("");
    setState("upload");
  }, []);

  const handleRetry = useCallback(() => {
    if (selectedFile) void analyzeImage(selectedFile);
  }, [analyzeImage, selectedFile]);

  const handleClearHistory = useCallback(() => {
    if (window.confirm(t.confirmClearHistory)) {
      void clearDiseaseHistory();
      setHistory([]);
      setHistoryError(false);
    }
  }, [t.confirmClearHistory]);

  return (
    <div className="mx-auto w-full min-w-0 max-w-3xl space-y-5 sm:space-y-7">
      <PageHeader
        eyebrow={t.sectionAiTools}
        title={t.diseaseDetectionTitle}
        description={t.diseaseDetectionSubtitle}
        actions={
          <button
            type="button"
            onClick={() => setShowHistory((current) => !current)}
            aria-expanded={showHistory}
            aria-controls="disease-history"
            className="inline-flex min-h-11 w-full items-center justify-center gap-2 rounded-xl border border-surface-200 bg-white px-4 py-2 text-sm font-semibold text-surface-700 shadow-sm transition-colors hover:bg-surface-50 dark:border-surface-700 dark:bg-surface-800 dark:text-surface-100 dark:hover:bg-surface-700 sm:w-auto"
          >
            <History className="h-4 w-4 text-primary-600 dark:text-primary-400" aria-hidden="true" />
            {showHistory ? t.hideScanHistory : t.viewScanHistory}
            {!showHistory && history.length > 0 && (
              <span className="rounded-full bg-surface-100 px-2 py-0.5 text-xs text-surface-600 dark:bg-surface-700 dark:text-surface-300">
                {history.length}
              </span>
            )}
          </button>
        }
      />

      {showHistory && (
        <section
          ref={historySectionRef}
          id="disease-history"
          aria-labelledby="disease-history-title"
          aria-busy={historyLoading}
          tabIndex={-1}
          className="scroll-mt-24 space-y-4 rounded-2xl border border-surface-200 bg-white p-4 shadow-sm dark:border-surface-700 dark:bg-surface-800 sm:p-6"
        >
          <div className="flex flex-col gap-3 border-b border-surface-100 pb-4 dark:border-surface-700 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex min-w-0 items-center gap-2">
              <History className="h-5 w-5 shrink-0 text-primary-600 dark:text-primary-400" aria-hidden="true" />
              <h2
                id="disease-history-title"
                className="text-base font-semibold text-surface-900 dark:text-surface-100"
              >
                {t.diseaseHistoryTitle}
              </h2>
            </div>
            {history.length > 0 && (
              <button
                type="button"
                onClick={handleClearHistory}
                disabled={historyLoading}
                className="inline-flex min-h-9 items-center justify-center gap-1.5 self-start rounded-lg px-2 text-xs font-semibold text-danger-600 hover:bg-danger-50 hover:underline disabled:cursor-not-allowed disabled:opacity-50 dark:text-danger-400 dark:hover:bg-surface-700 sm:self-auto"
              >
                <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                {t.clearHistory}
              </button>
            )}
          </div>

          {historyLoading && history.length === 0 && (
            <div
              className="flex items-center justify-center gap-2 py-8 text-sm text-surface-500 dark:text-surface-400"
              role="status"
              aria-live="polite"
            >
              <Loader2 className="h-4 w-4 animate-spin text-primary-500" aria-hidden="true" />
              <span>{t.loading}</span>
            </div>
          )}

          {historyError && (
            <div
              className="flex flex-col items-start justify-between gap-3 rounded-xl bg-danger-50 p-4 text-danger-600 dark:bg-surface-700 dark:text-danger-400 sm:flex-row sm:items-center"
              role="alert"
            >
              <div className="flex items-center gap-2 text-sm font-medium">
                <AlertCircle className="h-4 w-4 shrink-0" aria-hidden="true" />
                <span>{t.apiErrorTitle}</span>
              </div>
              <button
                type="button"
                onClick={() => void refreshHistory()}
                className="min-h-9 rounded-lg px-2 text-xs font-semibold underline underline-offset-2 hover:no-underline"
              >
                {t.tryAgain}
              </button>
            </div>
          )}

          {!historyLoading && !historyError && history.length === 0 && (
            <div
              className="flex flex-col items-center gap-2 py-8 text-center"
              role="status"
            >
              <History className="h-6 w-6 text-surface-400" aria-hidden="true" />
              <p className="text-sm font-medium text-surface-600 dark:text-surface-300">
                {t.cropHealthNoScans}
              </p>
            </div>
          )}

          {history.length > 0 && (
            <div className="divide-y divide-surface-100 dark:divide-surface-700">
              {history.map((record) => (
                <article
                  key={record.id}
                  className="flex flex-col gap-3 py-4 first:pt-0 last:pb-0 sm:flex-row sm:items-start sm:justify-between sm:gap-4"
                >
                  <div className="min-w-0 space-y-1.5">
                    <div className="flex flex-wrap items-center gap-2">
                      <h3 className="break-words text-sm font-semibold text-surface-800 dark:text-surface-100">
                        {record.predicted_disease}
                      </h3>
                      {record.isHealthy ? (
                        <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2 py-0.5 text-xs font-medium text-emerald-700 dark:bg-emerald-950/40 dark:text-emerald-300">
                          <CheckCircle2 className="h-3 w-3" aria-hidden="true" />
                          {t.healthy}
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 px-2 py-0.5 text-xs font-medium text-amber-700 dark:bg-amber-950/40 dark:text-amber-300">
                          <AlertTriangle className="h-3 w-3" aria-hidden="true" />
                          {t.affected}
                        </span>
                      )}
                    </div>
                    {record.predicted_crop && (
                      <p className="text-xs text-surface-500 dark:text-surface-400">
                        {t.crop}: {record.predicted_crop}
                      </p>
                    )}
                    {record.filename && (
                      <p className="break-all text-xs text-surface-500 dark:text-surface-400">
                        {record.filename}
                      </p>
                    )}
                  </div>
                  <div className="flex shrink-0 items-center justify-between gap-3 sm:flex-col sm:items-end">
                    <span
                      className="inline-block rounded-md bg-primary-50 px-2 py-1 text-xs font-bold text-primary-700 dark:bg-primary-900/30 dark:text-primary-300"
                      aria-label={`${t.confidence}: ${(record.confidence * 100).toFixed(1)}%`}
                    >
                      {(record.confidence * 100).toFixed(1)}%
                    </span>
                    <div className="flex items-center gap-1 text-[11px] text-surface-500 dark:text-surface-400">
                      <Clock className="h-3 w-3" aria-hidden="true" />
                      <time dateTime={record.timestamp}>
                        {new Date(record.timestamp).toLocaleDateString()}
                      </time>
                    </div>
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>
      )}

      {state === "upload" && (
        <div
          onDrop={handleDrop}
          onDragOver={(event) => {
            event.preventDefault();
            setIsDragging(true);
          }}
          onDragLeave={() => setIsDragging(false)}
          className={`flex flex-col items-center justify-center rounded-2xl border-2 border-dashed p-6 text-center transition-colors sm:p-10 ${
            isDragging
              ? "border-primary-500 bg-primary-50 dark:bg-primary-900/30"
              : "border-surface-300 bg-surface-50 hover:border-primary-400 hover:bg-primary-50/50 dark:border-surface-600 dark:hover:bg-primary-900/20"
          }`}
        >
          <div className="mb-4 rounded-2xl bg-surface-100 p-4 dark:bg-surface-700">
            <Upload className="h-8 w-8 text-surface-500 dark:text-surface-300" aria-hidden="true" />
          </div>
          <h2 className="text-lg font-semibold text-surface-800 dark:text-surface-100">
            {t.uploadPlantImage}
          </h2>
          <p className="mb-6 mt-1 text-sm text-surface-500 dark:text-surface-400">
            {t.dragDropText}
          </p>
          <label className="inline-flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-xl bg-primary-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-primary-700 focus-within:ring-2 focus-within:ring-primary-500 focus-within:ring-offset-2 dark:hover:bg-primary-500 dark:focus-within:ring-offset-surface-800">
            <Upload className="h-4 w-4" aria-hidden="true" />
            {t.chooseImage}
            <input
              type="file"
              accept="image/*"
              className="sr-only"
              onChange={(event) => {
                const file = event.currentTarget.files?.[0];
                event.currentTarget.value = "";
                handleFile(file);
              }}
            />
          </label>
        </div>
      )}

      {imageUrl && state !== "upload" && (
        <div className="space-y-5 sm:space-y-6">
          <div className="[&_button]:dark:bg-surface-800/90 [&_button]:dark:text-surface-100 [&_button]:dark:hover:bg-surface-700">
            <ImagePreview imageUrl={imageUrl} onClear={handleClear} />
          </div>

          {state === "loading" && (
            <div
              className="flex flex-col items-center justify-center rounded-2xl border border-surface-200 bg-white p-8 text-center dark:border-surface-700 dark:bg-surface-800 sm:p-12"
              role="status"
              aria-live="polite"
              aria-busy="true"
            >
              <Loader2 className="mb-4 h-10 w-10 animate-spin text-primary-500" aria-hidden="true" />
              <p className="text-lg font-semibold text-surface-800 dark:text-surface-100">
                {t.analyzing}
              </p>
              <div
                className="mt-5 h-2 w-full max-w-56 overflow-hidden rounded-full bg-surface-100 dark:bg-surface-700"
                role="progressbar"
                aria-label={t.analyzing}
              >
                <div className="h-full w-1/2 animate-pulse rounded-full bg-primary-500" />
              </div>
            </div>
          )}

          {state === "result" && prediction && (
            <div className="space-y-4">
              <div
                className="[&>div]:dark:border-surface-700 [&>div]:dark:bg-surface-800"
                role="status"
                aria-live="polite"
              >
                <DiseaseResultComponent
                  predictedDisease={prediction.predicted_disease}
                  confidence={prediction.confidence}
                />
              </div>
              <button
                type="button"
                onClick={handleClear}
                className="inline-flex min-h-11 w-full items-center justify-center gap-2 rounded-xl border border-surface-200 bg-white px-5 py-2.5 text-sm font-semibold text-surface-700 shadow-sm transition-colors hover:bg-surface-50 dark:border-surface-700 dark:bg-surface-800 dark:text-surface-100 dark:hover:bg-surface-700 sm:w-auto"
              >
                <RotateCcw className="h-4 w-4" aria-hidden="true" />
                {t.analyzeAnother}
              </button>
            </div>
          )}

          {state === "error" && (
            <div
              className="flex flex-col items-center rounded-2xl border border-danger-500/40 bg-danger-50 p-6 text-center dark:border-surface-600 dark:bg-surface-700 sm:p-8"
              role="alert"
            >
              <AlertCircle className="mb-3 h-8 w-8 text-danger-600 dark:text-danger-400" aria-hidden="true" />
              <p className="text-lg font-semibold text-danger-600 dark:text-danger-400">
                {t.unableToProcess}
              </p>
              {errorMessage && errorMessage !== t.unableToProcess && (
                <p className="mb-4 mt-2 break-words text-sm text-danger-600 dark:text-danger-400">
                  {errorMessage}
                </p>
              )}
              <div className="mt-5 flex w-full flex-col justify-center gap-3 sm:w-auto sm:flex-row">
                <button
                  type="button"
                  onClick={handleRetry}
                  disabled={!selectedFile}
                  className="inline-flex min-h-11 items-center justify-center gap-2 rounded-xl bg-danger-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-danger-500 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  <RotateCcw className="h-4 w-4" aria-hidden="true" />
                  {t.tryAgain}
                </button>
                <button
                  type="button"
                  onClick={handleClear}
                  className="inline-flex min-h-11 items-center justify-center gap-2 rounded-xl border border-danger-500/40 bg-white px-5 py-2.5 text-sm font-semibold text-danger-600 shadow-sm transition-colors hover:bg-danger-50 dark:border-surface-600 dark:bg-surface-800 dark:text-danger-400 dark:hover:bg-surface-700"
                >
                  {t.analyzeAnother}
                </button>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
