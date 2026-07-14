"use client";

/**
 * app/(dashboard)/notes/page.tsx
 * The core "Smart Notes" experience: list, create, edit, delete, search.
 * A note always requires a subject (see NoteCreate schema on the backend)
 * so this page pulls subjects in for the dropdown selector.
 */

import { useState } from "react";
import { Plus, Search, Trash2, Pencil } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent } from "@/components/ui/card";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { useNotes } from "@/hooks/use-notes";
import { useSubjects } from "@/hooks/use-subjects";
import type { Note } from "@/types";

export default function NotesPage() {
  const { subjects } = useSubjects();
  const { notes, isLoading, createNote, updateNote, deleteNote, searchNotes } = useNotes();

  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<Note[] | null>(null);

  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [editingNote, setEditingNote] = useState<Note | null>(null);
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [subjectId, setSubjectId] = useState<number | "">("");

  const displayedNotes = searchResults ?? notes;

  function openCreateDialog() {
    setEditingNote(null);
    setTitle("");
    setContent("");
    setSubjectId(subjects[0]?.id ?? "");
    setIsDialogOpen(true);
  }

  function openEditDialog(note: Note) {
    setEditingNote(note);
    setTitle(note.title);
    setContent(note.content);
    setSubjectId(note.subject_id);
    setIsDialogOpen(true);
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (subjectId === "") return;
    if (editingNote) {
      await updateNote(editingNote.id, { title, content, subject_id: subjectId });
    } else {
      await createNote({ title, content, subject_id: subjectId });
    }
    setIsDialogOpen(false);
  }

  async function handleDelete(id: number) {
    if (!confirm("Delete this note? This can't be undone from the UI.")) return;
    await deleteNote(id);
  }

  async function handleSearch(e: React.FormEvent) {
    e.preventDefault();
    if (!searchQuery.trim()) {
      setSearchResults(null);
      return;
    }
    const results = await searchNotes(searchQuery);
    setSearchResults(results);
  }

  function subjectName(id: number) {
    return subjects.find((s) => s.id === id)?.name ?? "Unknown subject";
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-neutral-900">Notes</h1>
          <p className="mt-1 text-sm text-neutral-500">Everything you&apos;ve written down, searchable.</p>
        </div>
        <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
          <DialogTrigger asChild>
            <Button onClick={openCreateDialog} disabled={subjects.length === 0}>
              <Plus className="h-4 w-4" /> New note
            </Button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>{editingNote ? "Edit note" : "New note"}</DialogTitle>
            </DialogHeader>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="space-y-1.5">
                <Label htmlFor="subject">Subject</Label>
                <select
                  id="subject"
                  required
                  value={subjectId}
                  onChange={(e) => setSubjectId(Number(e.target.value))}
                  className="flex h-10 w-full rounded-md border border-neutral-200 bg-white px-3 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-neutral-900"
                >
                  {subjects.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.name}
                    </option>
                  ))}
                </select>
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="title">Title</Label>
                <Input id="title" required value={title} onChange={(e) => setTitle(e.target.value)} placeholder="e.g. JWT authentication basics" />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="content">Content</Label>
                <Textarea id="content" rows={6} value={content} onChange={(e) => setContent(e.target.value)} placeholder="Write your note…" />
              </div>
              <Button type="submit" className="w-full">
                {editingNote ? "Save changes" : "Create note"}
              </Button>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      {subjects.length === 0 && (
        <p className="rounded-md bg-amber-50 p-3 text-sm text-amber-700">
          Create a subject first — every note needs to belong to one.
        </p>
      )}

      <form onSubmit={handleSearch} className="flex gap-2">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-neutral-400" />
          <Input
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search notes by title or content…"
            className="pl-9"
          />
        </div>
        <Button type="submit" variant="outline">
          Search
        </Button>
        {searchResults && (
          <Button
            type="button"
            variant="ghost"
            onClick={() => {
              setSearchQuery("");
              setSearchResults(null);
            }}
          >
            Clear
          </Button>
        )}
      </form>

      {isLoading ? (
        <p className="text-sm text-neutral-500">Loading notes…</p>
      ) : displayedNotes.length === 0 ? (
        <p className="text-sm text-neutral-400">No notes found.</p>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {displayedNotes.map((note) => (
            <Card key={note.id}>
              <CardContent className="p-5">
                <div className="flex items-start justify-between">
                  <p className="text-sm font-medium text-neutral-900">{note.title}</p>
                  <div className="flex gap-1">
                    <button onClick={() => openEditDialog(note)} className="rounded p-1 text-neutral-400 hover:bg-neutral-100 hover:text-neutral-900">
                      <Pencil className="h-3.5 w-3.5" />
                    </button>
                    <button onClick={() => handleDelete(note.id)} className="rounded p-1 text-neutral-400 hover:bg-red-50 hover:text-red-600">
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                </div>
                <p className="mt-1 line-clamp-3 text-xs text-neutral-500">{note.content || "No content"}</p>
                <p className="mt-3 text-xs font-medium text-neutral-400">{subjectName(note.subject_id)}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
