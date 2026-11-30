import { useCallback, useEffect, useMemo, useRef, useState, type FormEvent } from "react";
import {
  CalendarClock,
  Check,
  CheckCircle2,
  Clock3,
  ListChecks,
  Pencil,
  Plus,
  Search,
  Trash2,
  X,
} from "lucide-react";
import { useLanguage } from "../contexts/LanguageContext";
import type { Translations } from "../i18n/en";
import { Alert } from "../components/ui/Alert";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { Input } from "../components/ui/Input";
import { PageHeader } from "../components/ui/PageHeader";
import { Skeleton } from "../components/ui/Skeleton";
import { remindersApi } from "../features/reminders/remindersApi";
import {
  defaultReminderDateTime,
  filterReminders,
  fromDateTimeLocalValue,
  getReminderTiming,
  sortReminders,
  toDateTimeLocalValue,
  type ReminderFilter,
  type ReminderTiming,
} from "../features/reminders/reminderUtils";
import type { Reminder, ReminderPayload } from "../features/reminders/types";

const localeMap = {
  en: "en-IN",
  hi: "hi-IN",
  kn: "kn-IN",
  mr: "mr-IN",
} as const;

function errorMessage(error: unknown, fallback: string): string {
  return error instanceof Error && error.message ? error.message : fallback;
}

interface ReminderFormProps {
  reminder: Reminder | null;
  saving: boolean;
  onSave: (payload: ReminderPayload) => Promise<void>;
  onCancel: () => void;
}

function ReminderForm({ reminder, saving, onSave, onCancel }: ReminderFormProps) {
  const { t } = useLanguage();
  const titleRef = useRef<HTMLInputElement>(null);
  const [title, setTitle] = useState(reminder?.title ?? "");
  const [dueAt, setDueAt] = useState(
    reminder ? toDateTimeLocalValue(reminder.dueAt) : defaultReminderDateTime(),
  );
  const [notes, setNotes] = useState(reminder?.notes ?? "");
  const [errors, setErrors] = useState<{ title?: string; dueAt?: string }>({});
  const [submitError, setSubmitError] = useState<string | null>(null);

  useEffect(() => {
    titleRef.current?.focus();
  }, []);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const nextErrors: { title?: string; dueAt?: string } = {};
    if (!title.trim()) nextErrors.title = t.reminderTitleRequired;
    const normalizedDueAt = fromDateTimeLocalValue(dueAt);
    if (!normalizedDueAt) nextErrors.dueAt = t.reminderDateRequired;
    setErrors(nextErrors);
    setSubmitError(null);
    if (Object.keys(nextErrors).length > 0) return;

    try {
      await onSave({
        title: title.trim(),
        notes: notes.trim() || null,
        dueAt: normalizedDueAt!,
      });
    } catch (error) {
      setSubmitError(errorMessage(error, t.reminderSaveError));
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-5" noValidate>
      <div className="flex items-start justify-between gap-4">
        <div>
          <h2 id="reminder-dialog-title" className="text-xl font-bold text-surface-900 dark:text-white">
            {reminder ? t.reminderEditTitle : t.reminderNewTitle}
          </h2>
          <p className="mt-1 text-sm text-surface-600 dark:text-surface-400">
            {t.reminderFormDescription}
          </p>
        </div>
        <button
          type="button"
          onClick={onCancel}
          className="rounded-lg p-2 text-surface-500 hover:bg-surface-100 hover:text-surface-900 dark:hover:bg-surface-700 dark:hover:text-white"
          aria-label={t.closeDialog}
        >
          <X className="h-5 w-5" aria-hidden="true" />
        </button>
      </div>

      {submitError && (
        <Alert variant="danger" onDismiss={() => setSubmitError(null)}>
          {submitError}
        </Alert>
      )}

      <div className="space-y-1.5">
        <label htmlFor="reminder-title" className="text-sm font-medium text-surface-700 dark:text-surface-300">
          {t.reminderFieldTitle} <span className="text-danger-500">*</span>
        </label>
        <Input
          ref={titleRef}
          id="reminder-title"
          value={title}
          onChange={(event) => {
            setTitle(event.target.value);
            if (errors.title) setErrors((current) => ({ ...current, title: undefined }));
          }}
          placeholder={t.reminderTitlePlaceholder}
          maxLength={120}
          hasError={Boolean(errors.title)}
          aria-describedby={errors.title ? "reminder-title-error" : undefined}
          autoComplete="off"
        />
        {errors.title && (
          <p id="reminder-title-error" role="alert" className="text-xs font-medium text-danger-600 dark:text-danger-400">
            {errors.title}
          </p>
        )}
      </div>

      <div className="space-y-1.5">
        <label htmlFor="reminder-due" className="text-sm font-medium text-surface-700 dark:text-surface-300">
          {t.reminderFieldDueAt} <span className="text-danger-500">*</span>
        </label>
        <Input
          id="reminder-due"
          type="datetime-local"
          value={dueAt}
          onChange={(event) => {
            setDueAt(event.target.value);
            if (errors.dueAt) setErrors((current) => ({ ...current, dueAt: undefined }));
          }}
          hasError={Boolean(errors.dueAt)}
          aria-describedby={errors.dueAt ? "reminder-due-error" : undefined}
          className="dark:[color-scheme:dark]"
        />
        {errors.dueAt && (
          <p id="reminder-due-error" role="alert" className="text-xs font-medium text-danger-600 dark:text-danger-400">
            {errors.dueAt}
          </p>
        )}
      </div>

      <div className="space-y-1.5">
        <label htmlFor="reminder-notes" className="text-sm font-medium text-surface-700 dark:text-surface-300">
          {t.reminderFieldNotes}
        </label>
        <textarea
          id="reminder-notes"
          value={notes}
          onChange={(event) => setNotes(event.target.value)}
          placeholder={t.reminderNotesPlaceholder}
          maxLength={1000}
          rows={4}
          className="w-full resize-y rounded-xl border border-surface-200 bg-white px-4 py-3 text-sm text-surface-900 placeholder:text-surface-400 outline-none transition-colors focus:border-primary-500 focus-visible:ring-[3px] focus-visible:ring-primary-500/30 dark:border-surface-700 dark:bg-surface-800 dark:text-surface-100 dark:placeholder:text-surface-500"
        />
      </div>

      <div className="flex flex-col-reverse gap-2 border-t border-surface-100 pt-5 dark:border-surface-700 sm:flex-row sm:justify-end">
        <Button type="button" variant="secondary" onClick={onCancel} disabled={saving}>
          {t.reminderCancel}
        </Button>
        <Button type="submit" loading={saving} leftIcon={<Check className="h-4 w-4" />}>
          {reminder ? t.reminderSave : t.reminderCreate}
        </Button>
      </div>
    </form>
  );
}

const timingStyles: Record<ReminderTiming, { label: keyof Pick<Translations, "reminderStatusToday" | "reminderStatusOverdue" | "reminderStatusUpcoming" | "reminderStatusCompleted">; variant: "primary" | "success" | "warning" | "danger" | "default" }> = {
  today: { label: "reminderStatusToday", variant: "primary" },
  overdue: { label: "reminderStatusOverdue", variant: "danger" },
  upcoming: { label: "reminderStatusUpcoming", variant: "default" },
  completed: { label: "reminderStatusCompleted", variant: "success" },
};

export default function Reminders() {
  const { language, t } = useLanguage();
  const [reminders, setReminders] = useState<Reminder[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [filter, setFilter] = useState<ReminderFilter>("all");
  const [search, setSearch] = useState("");
  const [formOpen, setFormOpen] = useState(false);
  const [editing, setEditing] = useState<Reminder | null>(null);
  const [saving, setSaving] = useState(false);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [deleting, setDeleting] = useState<Reminder | null>(null);
  const [deleteBusy, setDeleteBusy] = useState(false);
  const formDialogRef = useRef<HTMLDialogElement>(null);
  const deleteDialogRef = useRef<HTMLDialogElement>(null);

  const loadReminders = useCallback(async () => {
    setLoading(true);
    setLoadError(null);
    try {
      setReminders(await remindersApi.list());
    } catch (error) {
      setLoadError(errorMessage(error, t.reminderLoadError));
    } finally {
      setLoading(false);
    }
  }, [t.reminderLoadError]);

  useEffect(() => {
    void loadReminders();
  }, [loadReminders]);

  useEffect(() => {
    const dialog = formDialogRef.current;
    if (!dialog) return;
    if (formOpen && !dialog.open) dialog.showModal();
    if (!formOpen && dialog.open) dialog.close();
  }, [formOpen]);

  useEffect(() => {
    const dialog = deleteDialogRef.current;
    if (!dialog) return;
    if (deleting && !dialog.open) dialog.showModal();
    if (!deleting && dialog.open) dialog.close();
  }, [deleting]);

  const counts = useMemo(() => {
    const now = Date.now();
    return {
      total: reminders.length,
      active: reminders.filter((item) => !item.completed).length,
      completed: reminders.filter((item) => item.completed).length,
      overdue: reminders.filter((item) => !item.completed && new Date(item.dueAt).getTime() < now).length,
    };
  }, [reminders]);

  const visibleReminders = useMemo(
    () => sortReminders(filterReminders(reminders, filter, search)),
    [reminders, filter, search],
  );

  function openNewReminder() {
    setEditing(null);
    setActionError(null);
    setFormOpen(true);
  }

  function openEditReminder(reminder: Reminder) {
    setEditing(reminder);
    setActionError(null);
    setFormOpen(true);
  }

  async function saveReminder(payload: ReminderPayload) {
    setSaving(true);
    try {
      const saved = editing
        ? await remindersApi.update(editing.id, payload)
        : await remindersApi.create(payload);
      setReminders((current) =>
        editing
          ? current.map((item) => (item.id === saved.id ? saved : item))
          : [saved, ...current],
      );
      setFormOpen(false);
      setEditing(null);
    } catch (error) {
      throw error;
    } finally {
      setSaving(false);
    }
  }

  async function toggleComplete(reminder: Reminder) {
    setBusyId(reminder.id);
    setActionError(null);
    try {
      const updated = await remindersApi.update(reminder.id, {
        completed: !reminder.completed,
      });
      setReminders((current) =>
        current.map((item) => (item.id === updated.id ? updated : item)),
      );
    } catch (error) {
      setActionError(errorMessage(error, t.reminderSaveError));
    } finally {
      setBusyId(null);
    }
  }

  async function deleteReminder() {
    if (!deleting) return;
    setDeleteBusy(true);
    setActionError(null);
    try {
      await remindersApi.remove(deleting.id);
      setReminders((current) => current.filter((item) => item.id !== deleting.id));
      setDeleting(null);
    } catch (error) {
      setActionError(errorMessage(error, t.reminderDeleteError));
      setDeleting(null);
    } finally {
      setDeleteBusy(false);
    }
  }

  const dateFormatter = useMemo(
    () => new Intl.DateTimeFormat(localeMap[language], {
      weekday: "short",
      day: "numeric",
      month: "short",
      year: "numeric",
      hour: "numeric",
      minute: "2-digit",
    }),
    [language],
  );

  const filters: { value: ReminderFilter; label: string }[] = [
    { value: "all", label: t.reminderFilterAll },
    { value: "upcoming", label: t.reminderFilterUpcoming },
    { value: "completed", label: t.reminderFilterCompleted },
  ];

  const stats = [
    { label: t.reminderTotal, value: counts.total, icon: ListChecks, tone: "bg-primary-50 text-primary-700 dark:bg-primary-900/30 dark:text-primary-300" },
    { label: t.reminderActive, value: counts.active, icon: Clock3, tone: "bg-blue-50 text-blue-700 dark:bg-blue-900/30 dark:text-blue-300" },
    { label: t.reminderCompleted, value: counts.completed, icon: CheckCircle2, tone: "bg-emerald-50 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300" },
    { label: t.reminderOverdue, value: counts.overdue, icon: CalendarClock, tone: "bg-amber-50 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300" },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow={t.reminderEyebrow}
        title={t.reminderTitle}
        description={t.reminderSubtitle}
        actions={
          <Button onClick={openNewReminder} leftIcon={<Plus className="h-4 w-4" />}>
            {t.reminderAdd}
          </Button>
        }
      />

      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {stats.map((stat) => (
          <Card key={stat.label} padding="md" className="flex items-center gap-3">
            <div className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-xl ${stat.tone}`}>
              <stat.icon className="h-5 w-5" aria-hidden="true" />
            </div>
            <div className="min-w-0">
              <p className="text-2xl font-bold leading-none text-surface-900 dark:text-white">{stat.value}</p>
              <p className="mt-1 truncate text-xs font-medium text-surface-500 dark:text-surface-400">{stat.label}</p>
            </div>
          </Card>
        ))}
      </div>

      {actionError && (
        <Alert variant="danger" onDismiss={() => setActionError(null)}>
          {actionError}
        </Alert>
      )}

      <Card padding="none" className="overflow-hidden">
        <div className="border-b border-surface-100 p-4 dark:border-surface-700 sm:p-5">
          <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
            <div className="relative w-full lg:max-w-md">
              <label htmlFor="reminder-search" className="sr-only">{t.reminderSearchPlaceholder}</label>
              <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-surface-400" aria-hidden="true" />
              <Input
                id="reminder-search"
                type="search"
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder={t.reminderSearchPlaceholder}
                className="pl-10"
              />
            </div>
            <div className="flex flex-wrap gap-1 rounded-xl bg-surface-100 p-1 dark:bg-surface-900" aria-label={t.reminderTitle}>
              {filters.map((item) => (
                <button
                  key={item.value}
                  type="button"
                  aria-pressed={filter === item.value}
                  onClick={() => setFilter(item.value)}
                  className={`min-h-9 rounded-lg px-4 text-sm font-medium transition-colors ${
                    filter === item.value
                      ? "bg-white text-primary-700 shadow-sm dark:bg-surface-700 dark:text-primary-300"
                      : "text-surface-600 hover:text-surface-900 dark:text-surface-400 dark:hover:text-white"
                  }`}
                >
                  {item.label}
                </button>
              ))}
            </div>
          </div>
        </div>

        {loading ? (
          <div className="space-y-3 p-4 sm:p-5" aria-busy="true" aria-label={t.loading}>
            {Array.from({ length: 4 }).map((_, index) => (
              <Skeleton key={index} className="h-24 rounded-xl" />
            ))}
          </div>
        ) : loadError ? (
          <div className="p-6 sm:p-8">
            <Alert variant="danger">{loadError}</Alert>
            <Button variant="secondary" className="mt-4" onClick={() => void loadReminders()}>
              {t.reminderRetry}
            </Button>
          </div>
        ) : visibleReminders.length === 0 ? (
          <div className="flex flex-col items-center px-6 py-14 text-center">
            <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-primary-50 text-primary-600 dark:bg-primary-900/30 dark:text-primary-300">
              <CalendarClock className="h-7 w-7" aria-hidden="true" />
            </div>
            <h2 className="mt-5 text-lg font-semibold text-surface-900 dark:text-white">
              {reminders.length === 0 ? t.reminderEmptyTitle : t.reminderNoResultsTitle}
            </h2>
            <p className="mt-2 max-w-sm text-sm text-surface-600 dark:text-surface-400">
              {reminders.length === 0 ? t.reminderEmptyBody : t.reminderNoResultsBody}
            </p>
            {reminders.length === 0 && (
              <Button className="mt-5" onClick={openNewReminder} leftIcon={<Plus className="h-4 w-4" />}>
                {t.reminderAdd}
              </Button>
            )}
          </div>
        ) : (
          <ul className="divide-y divide-surface-100 dark:divide-surface-700">
            {visibleReminders.map((reminder) => {
              const timing = getReminderTiming(reminder);
              const badge = timingStyles[timing];
              return (
                <li key={reminder.id} className="group p-4 transition-colors hover:bg-surface-50/70 dark:hover:bg-surface-800/50 sm:p-5">
                  <div className="flex items-start gap-3 sm:gap-4">
                    <label className="mt-0.5 flex shrink-0 cursor-pointer items-center">
                      <input
                        type="checkbox"
                        checked={reminder.completed}
                        disabled={busyId === reminder.id}
                        onChange={() => void toggleComplete(reminder)}
                        className="peer sr-only"
                      />
                      <span className="flex h-7 w-7 items-center justify-center rounded-full border-2 border-surface-300 text-transparent transition-colors hover:border-primary-500 peer-checked:border-primary-600 peer-checked:bg-primary-600 peer-checked:text-white peer-focus-visible:ring-[3px] peer-focus-visible:ring-primary-500/40 peer-disabled:opacity-50 dark:border-surface-600">
                        <Check className="h-4 w-4" aria-hidden="true" />
                      </span>
                      <span className="sr-only">
                        {reminder.completed ? t.reminderMarkActive : t.reminderMarkComplete}
                      </span>
                    </label>

                    <div className="min-w-0 flex-1">
                      <div className="flex flex-wrap items-center gap-2">
                        <h2 className={`text-base font-semibold leading-snug ${reminder.completed ? "text-surface-500 line-through dark:text-surface-400" : "text-surface-900 dark:text-surface-100"}`}>
                          {reminder.title}
                        </h2>
                        <Badge variant={badge.variant}>{t[badge.label]}</Badge>
                      </div>
                      {reminder.notes && (
                        <p className="mt-1.5 whitespace-pre-wrap break-words text-sm leading-relaxed text-surface-600 dark:text-surface-400">
                          {reminder.notes}
                        </p>
                      )}
                      <div className="mt-2 flex items-center gap-1.5 text-sm text-surface-500 dark:text-surface-400">
                        <CalendarClock className="h-4 w-4 shrink-0" aria-hidden="true" />
                        <time dateTime={reminder.dueAt}>{dateFormatter.format(new Date(reminder.dueAt))}</time>
                      </div>
                    </div>

                    <div className="flex shrink-0 items-center gap-1">
                      <Button
                        variant="ghost"
                        size="icon"
                        onClick={() => openEditReminder(reminder)}
                        aria-label={`${t.reminderEditAction}: ${reminder.title}`}
                        title={t.reminderEditAction}
                      >
                        <Pencil className="h-4 w-4" />
                      </Button>
                      <Button
                        variant="ghost"
                        size="icon"
                        onClick={() => setDeleting(reminder)}
                        aria-label={`${t.reminderDelete}: ${reminder.title}`}
                        title={t.reminderDelete}
                        className="text-danger-600 hover:bg-danger-50 hover:text-danger-700 dark:text-danger-400 dark:hover:bg-danger-900/20"
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                </li>
              );
            })}
          </ul>
        )}
        {!loading && !loadError && (
          <div className="border-t border-surface-100 px-4 py-3 dark:border-surface-700 sm:px-5">
            <p className="text-xs text-surface-500 dark:text-surface-400">
              {t.reminderShowingCount.replace("{shown}", String(visibleReminders.length)).replace("{total}", String(reminders.length))}
            </p>
          </div>
        )}
      </Card>

      <dialog
        ref={formDialogRef}
        onCancel={(event) => {
          event.preventDefault();
          setFormOpen(false);
          setEditing(null);
        }}
        onClose={() => {
          setFormOpen(false);
          setEditing(null);
        }}
        onClick={(event) => {
          if (event.target === event.currentTarget && !saving) {
            setFormOpen(false);
            setEditing(null);
          }
        }}
        className="m-auto max-h-[90dvh] w-[calc(100%_-_1.5rem)] max-w-lg overflow-y-auto rounded-2xl border border-surface-100 bg-white p-5 text-surface-900 shadow-2xl backdrop:bg-black/50 backdrop:backdrop-blur-sm dark:border-surface-700 dark:bg-surface-800 dark:text-surface-100 sm:p-6"
        aria-labelledby="reminder-dialog-title"
      >
        {formOpen && (
          <ReminderForm
            key={editing?.id ?? "new"}
            reminder={editing}
            saving={saving}
            onSave={saveReminder}
            onCancel={() => {
              setFormOpen(false);
              setEditing(null);
            }}
          />
        )}
      </dialog>

      <dialog
        ref={deleteDialogRef}
        onCancel={(event) => {
          event.preventDefault();
          setDeleting(null);
        }}
        onClose={() => setDeleting(null)}
        onClick={(event) => {
          if (event.target === event.currentTarget && !deleteBusy) setDeleting(null);
        }}
        className="m-auto w-[calc(100%_-_1.5rem)] max-w-md rounded-2xl border border-surface-100 bg-white p-6 text-surface-900 shadow-2xl backdrop:bg-black/50 backdrop:backdrop-blur-sm dark:border-surface-700 dark:bg-surface-800 dark:text-surface-100"
        aria-labelledby="reminder-delete-title"
      >
        {deleting && (
          <div>
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-danger-50 text-danger-600 dark:bg-danger-900/30 dark:text-danger-400">
              <Trash2 className="h-5 w-5" aria-hidden="true" />
            </div>
            <h2 id="reminder-delete-title" className="mt-4 text-xl font-bold">{t.reminderDeleteTitle}</h2>
            <p className="mt-2 text-sm leading-relaxed text-surface-600 dark:text-surface-400">{t.reminderDeleteBody}</p>
            <p className="mt-3 truncate rounded-lg bg-surface-50 px-3 py-2 text-sm font-medium dark:bg-surface-900">{deleting.title}</p>
            <div className="mt-6 flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
              <Button variant="secondary" onClick={() => setDeleting(null)} disabled={deleteBusy}>
                {t.reminderCancel}
              </Button>
              <Button variant="danger" onClick={() => void deleteReminder()} loading={deleteBusy} leftIcon={<Trash2 className="h-4 w-4" />}>
                {t.reminderConfirmDelete}
              </Button>
            </div>
          </div>
        )}
      </dialog>
    </div>
  );
}
