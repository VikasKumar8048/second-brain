/**
 * app/(dashboard)/layout.tsx
 * ---------------------------------------------------------------------
 * WHY THIS FILE EXISTS:
 *   Next.js "route groups" — the parentheses in `(dashboard)` — let us
 *   apply a shared layout (sidebar + auth protection) to a GROUP of
 *   routes (dashboard, subjects, notes, tasks, profile) without that
 *   `(dashboard)` segment showing up in the URL. `/dashboard` in the
 *   browser, not `/dashboard/dashboard`.
 *
 * HOW THIS CONNECTS:
 *   Every page.tsx under app/(dashboard)/* is rendered as `children` here,
 *   automatically wrapped in ProtectedRoute + Sidebar.
 */

import { Sidebar } from "@/components/layout/sidebar";
import { ProtectedRoute } from "@/components/shared/protected-route";

export default function DashboardGroupLayout({ children }: { children: React.ReactNode }) {
  return (
    <ProtectedRoute>
      <div className="flex">
        <Sidebar />
        <main className="flex-1 overflow-y-auto p-8">{children}</main>
      </div>
    </ProtectedRoute>
  );
}
