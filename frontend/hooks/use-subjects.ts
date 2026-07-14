/**
 * hooks/use-subjects.ts
 * ---------------------------------------------------------------------
 * WHY THIS FILE EXISTS:
 *   Encapsulates all Subject CRUD calls + loading/error state so pages
 *   don't repeat fetch/try-catch/setState boilerplate. Each resource
 *   (subjects, notes, tasks) gets its own hook following this same shape
 *   — a consistent, predictable pattern across the codebase.
 */

import { useCallback, useEffect, useState } from "react";
import { apiClient } from "@/lib/api-client";
import type { Subject } from "@/types";

interface CreateSubjectInput {
  name: string;
  description?: string;
  color?: string;
}

export function useSubjects() {
  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchSubjects = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const { data } = await apiClient.get<Subject[]>("/api/v1/subjects");
      setSubjects(data);
    } catch (err) {
      setError("Couldn't load subjects. Try refreshing.");
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchSubjects();
  }, [fetchSubjects]);

  async function createSubject(input: CreateSubjectInput) {
    const { data } = await apiClient.post<Subject>("/api/v1/subjects", input);
    setSubjects((prev) => [data, ...prev]);
    return data;
  }

  async function updateSubject(id: number, input: Partial<CreateSubjectInput>) {
    const { data } = await apiClient.put<Subject>(`/api/v1/subjects/${id}`, input);
    setSubjects((prev) => prev.map((s) => (s.id === id ? data : s)));
    return data;
  }

  async function deleteSubject(id: number) {
    await apiClient.delete(`/api/v1/subjects/${id}`);
    setSubjects((prev) => prev.filter((s) => s.id !== id));
  }

  return { subjects, isLoading, error, createSubject, updateSubject, deleteSubject, refetch: fetchSubjects };
}
