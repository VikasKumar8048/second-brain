/**
 * types/index.ts
 * ---------------------------------------------------------------------
 * WHY THIS FILE EXISTS:
 *   Mirrors the backend's Pydantic response schemas. Keeping these types
 *   in ONE file means every component/page imports from the same source
 *   of truth instead of re-declaring shapes inline (which drifts out of
 *   sync with the API over time).
 *
 * HOW THIS CONNECTS:
 *   These types match app/schemas/*.py on the backend 1:1. If you add a
 *   field to a Pydantic schema, mirror it here too.
 */

export interface User {
  id: number;
  email: string;
  full_name: string;
  created_at: string;
}

export interface Subject {
  id: number;
  name: string;
  description: string | null;
  color: string | null;
  owner_id: number;
  created_at: string;
  updated_at: string;
}

export interface SubjectWithStats extends Subject {
  notes_count: number;
  tasks_count: number;
}

export interface Note {
  id: number;
  title: string;
  content: string;
  owner_id: number;
  subject_id: number;
  created_at: string;
  updated_at: string;
}

export interface PaginatedNotes {
  items: Note[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export type TaskPriority = "low" | "medium" | "high";
export type TaskStatus = "todo" | "in_progress" | "done";

export interface Task {
  id: number;
  title: string;
  description: string | null;
  priority: TaskPriority;
  status: TaskStatus;
  due_date: string | null;
  subject_id: number | null;
  owner_id: number;
  created_at: string;
  updated_at: string;
}

export interface PDFDocument {
  id: number;
  original_filename: string;
  file_size_bytes: number;
  content_type: string;
  is_processed: boolean;
  owner_id: number;
  subject_id: number | null;
  created_at: string;
}

export interface DashboardData {
  total_subjects: number;
  total_notes: number;
  total_tasks: number;
  pending_tasks: number;
  recent_notes: Note[];
  recent_tasks: Task[];
  subjects: SubjectWithStats[];
}
