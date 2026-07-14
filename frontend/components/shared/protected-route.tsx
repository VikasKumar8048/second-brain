"use client";

/**
 * components/shared/protected-route.tsx
 * ---------------------------------------------------------------------
 * WHY THIS FILE EXISTS:
 *   Wraps every page inside app/(dashboard)/* so unauthenticated users
 *   get redirected to /login instead of seeing a broken page full of
 *   failed API calls. This is CLIENT-SIDE protection — a reasonable
 *   starting point for a learning project. A production app would pair
 *   this with server-side checks (e.g. middleware.ts) for defense in depth,
 *   which is a natural next milestone once you're comfortable with this.
 */

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/lib/stores/auth-store";

export function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const user = useAuthStore((s) => s.user);
  const isLoading = useAuthStore((s) => s.isLoading);

  useEffect(() => {
    if (!isLoading && !user) {
      router.push("/login");
    }
  }, [isLoading, user, router]);

  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center text-sm text-neutral-500">
        Loading your workspace…
      </div>
    );
  }

  if (!user) return null; // brief flash before redirect fires

  return <>{children}</>;
}
