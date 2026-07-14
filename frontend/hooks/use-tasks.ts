/**
 * hooks/use-tasks.ts
 * Same pattern as use-notes.ts / use-subjects.ts, with optional status filtering.
 */

import { useCallback, useEffect, useState } from "react";
import { apiClient } from "@/lib/api-client";
import type { Task, TaskPriority, TaskStatus } from "@/types";

interface CreateTaskInput {
  title: string;
  description?: string;
  priority: TaskPriority;
  status: TaskStatus;
  due_date?: string | null;
  subject_id?: number | null;
}

export function useTasks(statusFilter?: TaskStatus) {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchTasks = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const params: Record<string, string> = {};
      if (statusFilter) params.status = statusFilter;
      const { data } = await apiClient.get<Task[]>("/api/v1/tasks", { params });
      setTasks(data);
    } catch (err) {
      setError("Couldn't load tasks. Try refreshing.");
    } finally {
      setIsLoading(false);
    }
  }, [statusFilter]);

  useEffect(() => {
    fetchTasks();
  }, [fetchTasks]);

  async function createTask(input: CreateTaskInput) {
    const { data } = await apiClient.post<Task>("/api/v1/tasks", input);
    setTasks((prev) => [data, ...prev]);
    return data;
  }

  async function updateTask(id: number, input: Partial<CreateTaskInput>) {
    const { data } = await apiClient.put<Task>(`/api/v1/tasks/${id}`, input);
    setTasks((prev) => prev.map((t) => (t.id === id ? data : t)));
    return data;
  }

  async function deleteTask(id: number) {
    await apiClient.delete(`/api/v1/tasks/${id}`);
    setTasks((prev) => prev.filter((t) => t.id !== id));
  }

  return { tasks, isLoading, error, createTask, updateTask, deleteTask, refetch: fetchTasks };
}
