import type { Reminder } from "./types";

export type ReminderFilter = "all" | "upcoming" | "completed";
export type ReminderTiming = "completed" | "overdue" | "today" | "upcoming";

function pad(value: number): string {
  return String(value).padStart(2, "0");
}

export function toDateTimeLocalValue(value: string | Date): string {
  const date = typeof value === "string" ? new Date(value) : value;
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`;
}

export function fromDateTimeLocalValue(value: string): string | null {
  if (!value) return null;
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? null : date.toISOString();
}

export function defaultReminderDateTime(now = new Date()): string {
  const date = new Date(now);
  date.setHours(date.getHours() + 1, 0, 0, 0);
  return toDateTimeLocalValue(date);
}

export function isSameLocalDay(left: Date, right: Date): boolean {
  return (
    left.getFullYear() === right.getFullYear() &&
    left.getMonth() === right.getMonth() &&
    left.getDate() === right.getDate()
  );
}

export function getReminderTiming(reminder: Reminder, now = new Date()): ReminderTiming {
  if (reminder.completed) return "completed";
  const due = new Date(reminder.dueAt);
  if (due.getTime() < now.getTime()) return "overdue";
  if (isSameLocalDay(due, now)) return "today";
  return "upcoming";
}

export function filterReminders(
  reminders: Reminder[],
  filter: ReminderFilter,
  search: string,
  now = new Date(),
): Reminder[] {
  const query = search.trim().toLocaleLowerCase();
  return reminders.filter((reminder) => {
    if (filter === "completed" && !reminder.completed) return false;
    if (filter === "upcoming" && reminder.completed) return false;
    if (!query) return true;
    return `${reminder.title} ${reminder.notes ?? ""}`.toLocaleLowerCase().includes(query);
  });
}

export function sortReminders(reminders: Reminder[]): Reminder[] {
  return [...reminders].sort((left, right) => {
    if (left.completed !== right.completed) return left.completed ? 1 : -1;
    const dueDifference = new Date(left.dueAt).getTime() - new Date(right.dueAt).getTime();
    if (dueDifference !== 0) return dueDifference;
    return new Date(left.createdAt).getTime() - new Date(right.createdAt).getTime();
  });
}
