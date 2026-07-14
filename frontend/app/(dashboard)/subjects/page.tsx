"use client";

/**
 * app/(dashboard)/subjects/page.tsx
 * Lists all subjects as cards. Create/Edit happens via a Dialog so the
 * user never leaves this page — a common pattern for lightweight CRUD.
 */

import { useState } from "react";
import Link from "next/link";
import { Plus, Trash2, Pencil } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { useSubjects } from "@/hooks/use-subjects";
import type { Subject } from "@/types";

const SUBJECT_COLORS = ["#3b82f6", "#ef4444", "#10b981", "#f59e0b", "#8b5cf6", "#ec4899"];

export default function SubjectsPage() {
  const { subjects, isLoading, createSubject, updateSubject, deleteSubject } = useSubjects();
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [editingSubject, setEditingSubject] = useState<Subject | null>(null);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [color, setColor] = useState(SUBJECT_COLORS[0]);

  function openCreateDialog() {
    setEditingSubject(null);
    setName("");
    setDescription("");
    setColor(SUBJECT_COLORS[0]);
    setIsDialogOpen(true);
  }

  function openEditDialog(subject: Subject) {
    setEditingSubject(subject);
    setName(subject.name);
    setDescription(subject.description ?? "");
    setColor(subject.color ?? SUBJECT_COLORS[0]);
    setIsDialogOpen(true);
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (editingSubject) {
      await updateSubject(editingSubject.id, { name, description, color });
    } else {
      await createSubject({ name, description, color });
    }
    setIsDialogOpen(false);
  }

  async function handleDelete(id: number) {
    if (!confirm("Delete this subject? Its notes will remain but lose their grouping.")) return;
    await deleteSubject(id);
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-neutral-900">Subjects</h1>
          <p className="mt-1 text-sm text-neutral-500">The top-level folders for your knowledge.</p>
        </div>
        <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
          <DialogTrigger asChild>
            <Button onClick={openCreateDialog}>
              <Plus className="h-4 w-4" /> New subject
            </Button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>{editingSubject ? "Edit subject" : "New subject"}</DialogTitle>
            </DialogHeader>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="space-y-1.5">
                <Label htmlFor="name">Name</Label>
                <Input id="name" required value={name} onChange={(e) => setName(e.target.value)} placeholder="e.g. Backend Engineering" />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="description">Description</Label>
                <Textarea id="description" value={description} onChange={(e) => setDescription(e.target.value)} placeholder="What this subject covers" />
              </div>
              <div className="space-y-1.5">
                <Label>Color</Label>
                <div className="flex gap-2">
                  {SUBJECT_COLORS.map((c) => (
                    <button
                      key={c}
                      type="button"
                      onClick={() => setColor(c)}
                      className="h-7 w-7 rounded-full ring-offset-2 transition-shadow"
                      style={{ backgroundColor: c, boxShadow: color === c ? `0 0 0 2px ${c}` : "none" }}
                      aria-label={`Select color ${c}`}
                    />
                  ))}
                </div>
              </div>
              <Button type="submit" className="w-full">
                {editingSubject ? "Save changes" : "Create subject"}
              </Button>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      {isLoading ? (
        <p className="text-sm text-neutral-500">Loading subjects…</p>
      ) : subjects.length === 0 ? (
        <p className="text-sm text-neutral-400">No subjects yet. Create your first one to start organizing notes.</p>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {subjects.map((subject) => (
            <Card key={subject.id}>
              <CardHeader className="flex-row items-start justify-between space-y-0">
                <div className="flex items-center gap-2">
                  <span className="h-3 w-3 rounded-full" style={{ backgroundColor: subject.color ?? "#a3a3a3" }} />
                  <CardTitle>
                    <Link href={`/subjects/${subject.id}`} className="hover:underline">
                      {subject.name}
                    </Link>
                  </CardTitle>
                </div>
                <div className="flex gap-1">
                  <button onClick={() => openEditDialog(subject)} className="rounded p-1 text-neutral-400 hover:bg-neutral-100 hover:text-neutral-900">
                    <Pencil className="h-3.5 w-3.5" />
                  </button>
                  <button onClick={() => handleDelete(subject.id)} className="rounded p-1 text-neutral-400 hover:bg-red-50 hover:text-red-600">
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-neutral-500">{subject.description || "No description"}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
