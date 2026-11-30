import { apiFetch } from "../../lib/api/client";
import type { Reminder, ReminderPayload, ReminderUpdate } from "./types";

interface ReminderDto {
  id: string;
  title: string;
  notes: string | null;
  due_at: string;
  completed: boolean;
  completed_at: string | null;
  created_at: string;
  updated_at: string;
}

function fromDto(dto: ReminderDto): Reminder {
  return {
    id: dto.id,
    title: dto.title,
    notes: dto.notes,
    dueAt: dto.due_at,
    completed: dto.completed,
    completedAt: dto.completed_at,
    createdAt: dto.created_at,
    updatedAt: dto.updated_at,
  };
}

export const remindersApi = {
  async list(): Promise<Reminder[]> {
    const data = await apiFetch<{ reminders: ReminderDto[] }>("/api/reminders");
    return data.reminders.map(fromDto);
  },

  async create(payload: ReminderPayload): Promise<Reminder> {
    const data = await apiFetch<ReminderDto>("/api/reminders", {
      method: "POST",
      body: JSON.stringify({
        title: payload.title,
        notes: payload.notes,
        due_at: payload.dueAt,
      }),
    });
    return fromDto(data);
  },

  async update(id: string, payload: ReminderUpdate): Promise<Reminder> {
    const data = await apiFetch<ReminderDto>(`/api/reminders/${encodeURIComponent(id)}`, {
      method: "PATCH",
      body: JSON.stringify({
        ...("title" in payload ? { title: payload.title } : {}),
        ...("notes" in payload ? { notes: payload.notes } : {}),
        ...("dueAt" in payload ? { due_at: payload.dueAt } : {}),
        ...("completed" in payload ? { completed: payload.completed } : {}),
      }),
    });
    return fromDto(data);
  },

  async remove(id: string): Promise<void> {
    await apiFetch<void>(`/api/reminders/${encodeURIComponent(id)}`, {
      method: "DELETE",
    });
  },
};
