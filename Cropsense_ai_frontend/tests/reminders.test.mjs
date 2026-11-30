import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import {
  defaultReminderDateTime,
  filterReminders,
  fromDateTimeLocalValue,
  getReminderTiming,
  sortReminders,
  toDateTimeLocalValue,
} from "../src/features/reminders/reminderUtils.ts";

function reminder(overrides = {}) {
  return {
    id: "reminder-1",
    title: "Irrigate north field",
    notes: "Use drip line",
    dueAt: "2026-11-29T08:00:00.000Z",
    completed: false,
    completedAt: null,
    createdAt: "2026-11-28T08:00:00.000Z",
    updatedAt: "2026-11-28T08:00:00.000Z",
    ...overrides,
  };
}

test("datetime-local values round trip through UTC ISO timestamps", () => {
  const localValue = toDateTimeLocalValue(new Date(2026, 10, 29, 10, 30));
  assert.equal(localValue, "2026-11-29T10:30");
  const iso = fromDateTimeLocalValue(localValue);
  assert.ok(iso);
  assert.equal(new Date(iso).getTime(), new Date(2026, 10, 29, 10, 30).getTime());
  assert.equal(toDateTimeLocalValue(iso), localValue);
  assert.equal(fromDateTimeLocalValue(""), null);
  assert.equal(fromDateTimeLocalValue("not-a-date"), null);
});

test("new reminders default to the next local hour", () => {
  const value = defaultReminderDateTime(new Date(2026, 10, 29, 10, 30));
  assert.equal(value, "2026-11-29T11:00");
});

test("reminder timing distinguishes completed, overdue, today, and upcoming", () => {
  const now = new Date("2026-11-29T12:00:00Z");
  assert.equal(getReminderTiming(reminder(), now), "overdue");
  assert.equal(getReminderTiming(reminder({ dueAt: "2026-11-29T13:00:00Z" }), now), "today");
  assert.equal(getReminderTiming(reminder({ dueAt: "2026-11-30T13:00:00Z" }), now), "upcoming");
  assert.equal(getReminderTiming(reminder({ completed: true }), now), "completed");
});

test("filters include overdue reminders in active and search titles and notes", () => {
  const items = [
    reminder({ id: "one" }),
    reminder({ id: "two", completed: true, title: "Harvest" }),
    reminder({ id: "three", dueAt: "2026-12-01T08:00:00Z", notes: "West plot" }),
  ];
  assert.deepEqual(filterReminders(items, "all", "", new Date("2026-11-29T12:00:00Z")).map((item) => item.id), ["one", "two", "three"]);
  assert.deepEqual(filterReminders(items, "upcoming", "", new Date("2026-11-29T12:00:00Z")).map((item) => item.id), ["one", "three"]);
  assert.deepEqual(filterReminders(items, "completed", "").map((item) => item.id), ["two"]);
  assert.deepEqual(filterReminders(items, "all", "drip").map((item) => item.id), ["one", "two"]);
  assert.deepEqual(filterReminders(items, "all", "WEST").map((item) => item.id), ["three"]);
});

test("sorting keeps pending tasks first and orders them by due date", () => {
  const items = [
    reminder({ id: "done", completed: true, dueAt: "2026-11-01T08:00:00Z" }),
    reminder({ id: "later", dueAt: "2026-12-01T08:00:00Z" }),
    reminder({ id: "earlier", dueAt: "2026-11-30T08:00:00Z" }),
  ];
  assert.deepEqual(sortReminders(items).map((item) => item.id), ["earlier", "later", "done"]);
  assert.deepEqual(items.map((item) => item.id), ["done", "later", "earlier"]);
});

test("reminder route, navigation, API, and page affordances are connected", () => {
  const page = readFileSync(new URL("../src/pages/Reminders.tsx", import.meta.url), "utf8");
  const app = readFileSync(new URL("../src/App.tsx", import.meta.url), "utf8");
  const sidebar = readFileSync(new URL("../src/components/Sidebar.tsx", import.meta.url), "utf8");
  const api = readFileSync(new URL("../src/features/reminders/remindersApi.ts", import.meta.url), "utf8");

  assert.match(app, /path="\/reminders"/);
  assert.match(app, /<Reminders \/>/);
  assert.match(sidebar, /to: "\/reminders"/);
  assert.match(api, /apiFetch<\{ reminders: ReminderDto\[\] \}>\("\/api\/reminders"/);
  assert.match(api, /method: "PATCH"/);
  assert.match(api, /method: "DELETE"/);
  assert.match(page, /type="datetime-local"/);
  assert.match(page, /type="checkbox"/);
  assert.match(page, /reminderDeleteTitle/);
  assert.match(page, /reminderFilterUpcoming/);
});
