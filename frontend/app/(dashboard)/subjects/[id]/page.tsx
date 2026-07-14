"use client";

/**
 * app/(dashboard)/subjects/[id]/page.tsx
 * Shows a single subject's notes — this is the "Knowledge Collections"
 * hierarchy in practice: Subject -> Notes.
 */

import { useParams } from "next/navigation";
import Link from "next/link";
import { useNotes } from "@/hooks/use-notes";
import { Card, CardContent } from "@/components/ui/card";

export default function SubjectDetailPage() {
  const params = useParams<{ id: string }>();
  const subjectId = Number(params.id);
  const { notes, isLoading } = useNotes(subjectId);

  return (
    <div className="space-y-6">
      <div>
        <Link href="/subjects" className="text-sm text-neutral-500 hover:underline">
          ← Back to subjects
        </Link>
        <h1 className="mt-2 text-2xl font-semibold text-neutral-900">Notes in this subject</h1>
      </div>

      {isLoading ? (
        <p className="text-sm text-neutral-500">Loading notes…</p>
      ) : notes.length === 0 ? (
        <p className="text-sm text-neutral-400">
          No notes here yet.{" "}
          <Link href="/notes" className="font-medium text-neutral-900 hover:underline">
            Add one from the Notes page
          </Link>
          .
        </p>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {notes.map((note) => (
            <Card key={note.id}>
              <CardContent className="p-5">
                <p className="text-sm font-medium text-neutral-900">{note.title}</p>
                <p className="mt-1 line-clamp-3 text-xs text-neutral-500">{note.content || "No content"}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
