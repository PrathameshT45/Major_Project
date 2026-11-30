export interface Reminder {
  id: string;
  title: string;
  notes: string | null;
  dueAt: string;
  completed: boolean;
  completedAt: string | null;
  createdAt: string;
  updatedAt: string;
}

export interface ReminderPayload {
  title: string;
  notes: string | null;
  dueAt: string;
}

export type ReminderUpdate = Partial<ReminderPayload> & { completed?: boolean };
