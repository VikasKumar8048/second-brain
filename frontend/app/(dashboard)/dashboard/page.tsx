"use client";

/**
 * app/(dashboard)/dashboard/page.tsx
 * The landing page after login: a single-glance overview pulled from the
 * backend's aggregate /api/v1/dashboard endpoint (see DashboardService).
 */

import Link from "next/link";
import { BookOpen, StickyNote, CheckSquare, Clock } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { useDashboard } from "@/hooks/use-dashboard";
import { useAuth } from "@/hooks/use-auth";

const STAT_CARDS = [
  { key: "total_subjects" as const, label: "Subjects", icon: BookOpen },
  { key: "total_notes" as const, label: "Notes", icon: StickyNote },
  { key: "total_tasks" as const, label: "Tasks", icon: CheckSquare },
  { key: "pending_tasks" as const, label: "Pending", icon: Clock },
];

export default function DashboardPage() {
  const { user } = useAuth();
  const { dashboard, isLoading, error } = useDashboard();

  if (isLoading) {
    return <p className="text-sm text-neutral-500">Loading your dashboard…</p>;
  }

  if (error || !dashboard) {
    return <p className="text-sm text-red-600">{error ?? "Something went wrong."}</p>;
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-semibold text-neutral-900">
          Welcome back, {user?.full_name?.split(" ")[0]}
        </h1>
        <p className="mt-1 text-sm text-neutral-500">Here&apos;s what&apos;s in your Second Brain today.</p>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        {STAT_CARDS.map(({ key, label, icon: Icon }) => (
          <Card key={key}>
            <CardContent className="flex items-center justify-between p-5">
              <div>
                <p className="text-sm text-neutral-500">{label}</p>
                <p className="mt-1 text-2xl font-semibold text-neutral-900">{dashboard[key]}</p>
              </div>
              <Icon className="h-5 w-5 text-neutral-400" strokeWidth={1.75} />
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        {/* Recent notes */}
        <Card>
          <CardHeader>
            <CardTitle>Recent notes</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {dashboard.recent_notes.length === 0 && (
              <p className="text-sm text-neutral-400">No notes yet. Create your first one.</p>
            )}
            {dashboard.recent_notes.map((note) => (
              <Link
                key={note.id}
                href={`/notes?note=${note.id}`}
                className="block rounded-md border border-neutral-100 p-3 transition-colors hover:border-neutral-300"
              >
                <p className="text-sm font-medium text-neutral-900">{note.title}</p>
                <p className="mt-1 line-clamp-1 text-xs text-neutral-500">{note.content || "No content"}</p>
              </Link>
            ))}
          </CardContent>
        </Card>

        {/* Recent tasks */}
        <Card>
          <CardHeader>
            <CardTitle>Recent tasks</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {dashboard.recent_tasks.length === 0 && (
              <p className="text-sm text-neutral-400">No tasks yet. Add something to get done.</p>
            )}
            {dashboard.recent_tasks.map((task) => (
              <div
                key={task.id}
                className="flex items-center justify-between rounded-md border border-neutral-100 p-3"
              >
                <p className="text-sm font-medium text-neutral-900">{task.title}</p>
                <Badge variant={task.status === "done" ? "success" : "secondary"}>
                  {task.status.replace("_", " ")}
                </Badge>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>

      {/* Subjects overview */}
      <Card>
        <CardHeader>
          <CardTitle>Subjects</CardTitle>
        </CardHeader>
        <CardContent>
          {dashboard.subjects.length === 0 ? (
            <p className="text-sm text-neutral-400">
              No subjects yet.{" "}
              <Link href="/subjects" className="font-medium text-neutral-900 hover:underline">
                Create your first subject
              </Link>
              .
            </p>
          ) : (
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {dashboard.subjects.map((subject) => (
                <Link
                  key={subject.id}
                  href={`/subjects/${subject.id}`}
                  className="rounded-md border border-neutral-100 p-3 transition-colors hover:border-neutral-300"
                >
                  <p className="text-sm font-medium text-neutral-900">{subject.name}</p>
                  <p className="mt-1 text-xs text-neutral-500">{subject.notes_count} notes</p>
                </Link>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
