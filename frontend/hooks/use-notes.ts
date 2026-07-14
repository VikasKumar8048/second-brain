/**
 * hooks/use-notes.ts
 * Mirrors use-subjects.ts's shape. Supports optional subject_id filtering
 * and a separate searchNotes() call for the search bar on the Notes page.
 */

import { useCallback, useEffect, useState } from "react";
import { apiClient } from "@/lib/api-client";
import type { Note, PaginatedNotes } from "@/types";

interface CreateNoteInput {
  title: string;
  content: string;
  subject_id: number;
}

export function useNotes(subjectId?: number) {
  const [notes, setNotes] = useState<Note[]>([]);
  const [total, setTotal] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchNotes = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const params: Record<string, string | number> = { page: 1, page_size: 50 };
      if (subjectId) params.subject_id = subjectId;
      const { data } = await apiClient.get<PaginatedNotes>("/api/v1/notes", { params });
      setNotes(data.items);
      setTotal(data.total);
    } catch (err) {
      setError("Couldn't load notes. Try refreshing.");
    } finally {
      setIsLoading(false);
    }
  }, [subjectId]);

  useEffect(() => {
    fetchNotes();
  }, [fetchNotes]);

  async function createNote(input: CreateNoteInput) {
    const { data } = await apiClient.post<Note>("/api/v1/notes", input);
    setNotes((prev) => [data, ...prev]);
    return data;
  }

  async function updateNote(id: number, input: Partial<CreateNoteInput>) {
    const { data } = await apiClient.put<Note>(`/api/v1/notes/${id}`, input);
    setNotes((prev) => prev.map((n) => (n.id === id ? data : n)));
    return data;
  }

  async function deleteNote(id: number) {
    await apiClient.delete(`/api/v1/notes/${id}`);
    setNotes((prev) => prev.filter((n) => n.id !== id));
  }

  async function searchNotes(query: string): Promise<Note[]> {
    if (!query.trim()) return notes;
    const { data } = await apiClient.get<Note[]>("/api/v1/notes/search", {
      params: { q: query },
    });
    return data;
  }

  return { notes, total, isLoading, error, createNote, updateNote, deleteNote, searchNotes, refetch: fetchNotes };
}
